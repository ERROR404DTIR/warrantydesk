#!/usr/bin/env python3
"""Local warranty register with expiry calculations and iCalendar export."""
import argparse,calendar,sqlite3,sys
from pathlib import Path
from datetime import date,timedelta

def add_months(day,months):
    index=day.year*12+day.month-1+months
    year,month=divmod(index,12); month+=1
    return date(year,month,min(day.day,calendar.monthrange(year,month)[1]))

def connect(path):
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS warranties(id INTEGER PRIMARY KEY,item TEXT NOT NULL,vendor TEXT NOT NULL,purchased TEXT NOT NULL,months INTEGER NOT NULL,notes TEXT NOT NULL DEFAULT '')""")
    return db

def add_item(db,item,vendor,purchased,months,notes=""):
    date.fromisoformat(purchased)
    if not item.strip() or months<0: raise ValueError("item is required and months cannot be negative")
    cur=db.execute("INSERT INTO warranties(item,vendor,purchased,months,notes) VALUES(?,?,?,?,?)",(item.strip(),vendor.strip(),purchased,months,notes.strip()))
    db.commit(); return cur.lastrowid

def rows(db):
    result=[]
    for r in db.execute("SELECT * FROM warranties ORDER BY purchased"):
        expiry=add_months(date.fromisoformat(r["purchased"]),r["months"])
        result.append((r,expiry))
    return result

def due_items(db,within,today=None):
    if within<0: raise ValueError("within must be zero or greater")
    today=today or date.today()
    return [(r,d) for r,d in rows(db) if today<=d<=today+timedelta(days=within)]

def ics_escape(s):
    return str(s).replace("\\","\\\\").replace(",","\\,").replace(";","\\;").replace("\n","\\n")

def make_ics(items):
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//WarrantyDesk//EN"]
    for r,expiry in items:
        lines += ["BEGIN:VEVENT",f"UID:warranty-{r['id']}@warrantydesk",f"DTSTART;VALUE=DATE:{expiry.strftime('%Y%m%d')}",f"SUMMARY:{ics_escape(r['item'])} warranty ends",f"DESCRIPTION:{ics_escape(r['vendor']+' '+r['notes'])}","END:VEVENT"]
    return "\r\n".join(lines+["END:VCALENDAR",""])

def self_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        db=connect(Path(d)/"w.db"); add_item(db,"Monitor","Shop","2024-01-31",1)
        assert rows(db)[0][1]==date(2024,2,29)
        assert "BEGIN:VCALENDAR" in make_ics(due_items(db,400,today=date(2023,1,1)))
        db.close()
    print("WarrantyDesk self-test: OK")

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--db",default="warrantydesk.db"); p.add_argument("--self-test",action="store_true")
    s=p.add_subparsers(dest="cmd")
    a=s.add_parser("add"); a.add_argument("item"); a.add_argument("--vendor",default=""); a.add_argument("--purchased",required=True); a.add_argument("--months",type=int,required=True); a.add_argument("--notes",default="")
    s.add_parser("list")
    d=s.add_parser("due"); d.add_argument("--within",type=int,default=30)
    c=s.add_parser("calendar"); c.add_argument("--within",type=int,default=90); c.add_argument("--output",type=Path,required=True)
    x=p.parse_args()
    if x.self_test: self_test(); return 0
    if not x.cmd: p.print_help(); return 2
    try:
        db=connect(x.db)
        if x.cmd=="add": print(add_item(db,x.item,x.vendor,x.purchased,x.months,x.notes))
        elif x.cmd=="list":
            for r,e in rows(db): print(f"{r['id']} {r['item']} — {r['vendor']} — expires {e}")
        elif x.cmd=="due":
            for r,e in due_items(db,x.within): print(f"{r['id']} {r['item']} — {e}")
        elif x.cmd=="calendar":
            x.output.write_text(make_ics(due_items(db,x.within)),encoding="utf-8"); print(x.output)
        db.close(); return 0
    except (ValueError,OSError,sqlite3.Error) as exc: print(f"error: {exc}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
