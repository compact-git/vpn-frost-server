"""ユーザーのまとめて登録(CSV)と、有効期限の書き方。

CSV の列: ユーザー名, パスワード, 表示名, メモ, 有効期限
- 1 行目の見出しはあってもなくてもよい(日本語・英語)。「#」で始まる行は説明として読み飛ばす
- 有効期限は yyyymmdd(例 20271231)・yyyy-mm-dd・yyyy/mm/dd。その日の終わり(23:59:59)まで使える。空欄は無期限
- 登録できない行は、理由をつけて「スキップ」として返す(登録はほかの行だけ続ける)
"""
import csv
import datetime
import io
import re

from . import strongswan as W

MAX_ROWS = 500
MIN_PW = 8
NO_EXPIRE = "1970-01-01T00:00:00.000Z"     # SoftEther の「無期限」

HEADERS = {
    "name": ("ユーザー名", "ユーザ名", "名前", "name", "user", "username"),
    "password": ("パスワード", "password", "pass"),
    "realname": ("表示名", "本名", "氏名", "realname", "display name", "fullname"),
    "note": ("メモ", "説明", "note", "memo", "comment"),
    "expires": ("有効期限", "期限", "expires", "expire", "expiry", "expiration"),
}
ORDER = ("name", "password", "realname", "note", "expires")

# スキップの理由(画面と CLI でそのまま出す)
REASONS = {
    "exists": "同一ユーザー名があるため登録をスキップしました",
    "no_password": "パスワードの設定がないため登録をスキップしました",
    "short_password": "パスワードが%d文字未満のため登録をスキップしました" % MIN_PW,
    "bad_name": "使用出来ない文字があるため登録をスキップしました",
    "no_name": "ユーザー名の設定がないため登録をスキップしました",
    "dup": "一覧に同一ユーザーが複数記録されているため登録をスキップしました",
    "bad_expires": "有効期限の書き方が正しくないため登録をスキップしました",
    "expired": "有効期限が過ぎているため登録をスキップしました",
    "too_many": "一度に登録できるのは%d行までのため登録をスキップしました" % MAX_ROWS,
    "failed": "登録できなかったため登録をスキップしました",
}


def message(line, name, reason, detail=""):
    r = REASONS.get(reason, reason)
    if detail:
        r += "(%s)" % detail
    return "スキップ：%s。行：%s ユーザー名：%s" % (r, line, name)


def parse_expires(s):
    """有効期限の文字を、SoftEther の形(UTC)にする。空なら無期限。
    戻り値: (SoftEther の日時の文字, エラーの理由 or "")"""
    s = (s or "").strip()
    if not s or s in ("無期限", "なし", "-"):
        return NO_EXPIRE, ""
    m = re.fullmatch(r"(\d{4})[-/.]?(\d{1,2})[-/.]?(\d{1,2})", s)
    if not m or (len(s) == 8 and not s.isdigit()):
        return "", "bad_expires"
    try:
        day = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return "", "bad_expires"
    # その日の終わりまで(このサーバーの時刻)
    end = datetime.datetime.combine(day, datetime.time(23, 59, 59)).astimezone()
    if end < datetime.datetime.now().astimezone():
        return "", "expired"
    return end.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"), ""


def show_expires(dt_str):
    """SoftEther の日時を、画面に出す yyyy-mm-dd(このサーバーの時刻)に。無期限は ""。"""
    if not dt_str or dt_str.startswith("1970-01-01"):
        return ""
    try:
        d = datetime.datetime.strptime(dt_str[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return ""
    return d.astimezone().strftime("%Y-%m-%d")


def decode(data):
    """CSV のバイト列を文字にする(UTF-8〔BOM つきも〕→ Shift_JIS の順に試す)。"""
    for enc in ("utf-8-sig", "cp932"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def parse_csv(text):
    """CSV(またはタブ区切り)を行の一覧にする。各行は {"line": 行番号, "name": …, …}。
    行番号はファイルの何行目か(見出し・説明の行も数える。Excel で探しやすいように)。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    sample = "\n".join(ln for ln in text.split("\n") if ln and not ln.startswith("#"))[:2000]
    delim = "\t" if sample.count("\t") > sample.count(",") else ","
    rows, cols = [], None
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    start = 1
    for rec in reader:
        line = start
        start = reader.line_num + 1
        if not rec or all(not c.strip() for c in rec) or rec[0].lstrip().startswith("#"):
            continue
        if cols is None:
            low = [c.strip().lower() for c in rec]
            found = {}
            for key, names in HEADERS.items():
                for i, c in enumerate(low):
                    if c in [n.lower() for n in names]:
                        found[key] = i
            if "name" in found:          # 見出しの行
                cols = found
                continue
            cols = {k: i for i, k in enumerate(ORDER)}
        row = {"line": line}
        for key in ORDER:
            i = cols.get(key)
            row[key] = rec[i] if i is not None and i < len(rec) else ""
        rows.append(row)
    return rows


def check(rows, existing):
    """登録する行と、スキップする行に分ける。existing はいまいるユーザー名(小文字)の集合。
    戻り値: (登録する行の一覧, スキップの一覧 [(行, 理由, くわしく)])"""
    ok, skipped = [], []
    counts = {}
    for r in rows:
        n = (r.get("name") or "").strip().lower()
        if n:
            counts[n] = counts.get(n, 0) + 1
    for i, r in enumerate(rows):
        name = (r.get("name") or "").strip()
        r = dict(r, name=name, realname=(r.get("realname") or "").strip(), note=(r.get("note") or "").strip())
        pw = r.get("password") or ""
        if i >= MAX_ROWS:
            skipped.append((r, "too_many", ""))
        elif not name:
            skipped.append((r, "no_name", ""))
        elif not W.USERNAME_RE.match(name):
            skipped.append((r, "bad_name", ""))
        elif counts.get(name.lower(), 0) > 1:
            skipped.append((r, "dup", ""))
        elif name.lower() in existing:
            skipped.append((r, "exists", ""))
        elif not pw:
            skipped.append((r, "no_password", ""))
        elif len(pw) < MIN_PW:
            skipped.append((r, "short_password", ""))
        else:
            exp, err = parse_expires(r.get("expires"))
            if err:
                skipped.append((r, err, ""))
            else:
                ok.append(dict(r, expires_dt=exp))
    return ok, skipped


def import_rows(se, hub, rows):
    """まとめて登録する。戻り値: {"added": [名前…], "skipped": [{line, name, reason, message, row}]}"""
    existing = {u.get("Name_str", "").lower() for u in se.users(hub)}
    ok, skipped = check(rows, existing)
    added = []
    for r in ok:
        try:
            se.create_user(hub, r["name"], r["password"], r["realname"], r["note"], expires=r["expires_dt"])
            added.append(r["name"])
        except Exception as e:  # noqa  1 人だめでも、ほかは続ける
            skipped.append((r, "failed", str(e)[:120]))
    skipped.sort(key=lambda x: (int(x[0].get("line") or 0)))
    out = []
    for r, reason, detail in skipped:
        out.append({"line": r.get("line", ""), "name": r.get("name", ""), "reason": reason,
                    "message": message(r.get("line", ""), r.get("name", ""), reason, detail),
                    "row": {k: r.get(k, "") for k in ORDER}})
    return {"added": added, "skipped": out}
