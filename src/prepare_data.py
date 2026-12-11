"""Prepare analysis-only survey data from an authorized original XLSX or CSV export."""
import csv, sys, json, re, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def load_rows(path):
    if Path(path).suffix.lower() != '.xlsx':
        with open(path,encoding='utf-8-sig',newline='') as f:
            return list(csv.reader(f))[1:]
    with zipfile.ZipFile(path) as z:
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rows=[]
        for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//s:row',ns):
            fields=['']*23
            for cell in row:
                col=re.match('[A-Z]+',cell.get('r')).group()
                if len(col)!=1 or not 'A'<=col<='W': continue
                i=ord(col)-65
                v=cell.find('s:v',ns); inline=cell.find('s:is',ns)
                val=v.text if v is not None else ''.join(inline.itertext()) if inline is not None else ''
                fields[i]=strings[int(val)] if cell.get('t')=='s' and val else val or ''
                if i in (6,7,9,10,11,12,16,17,19,20,21,22) and re.fullmatch(r'[1-5]\.0',fields[i]): fields[i]=fields[i][0]
            rows.append(fields)
    return rows[1:]

def main(path):
    rows=load_rows(path)
    dedup={}; total=0
    for i,row in enumerate(rows):
        if not row or not row[0]: continue
        total+=1
        row+=['']*max(0,23-len(row))
        email=row[1].strip().casefold(); lang=row[2]
        if not email or lang not in ('Қазақша','Русский'): continue
        v=row[3:13] if lang=='Қазақша' else row[13:23]
        age=next((g for g in ('18-30','31-50','51+') if v[0].startswith(g.rstrip('+'))),None)
        complete=bool(age) and all(x.strip() for x in v)
        rank=(complete,i)
        if email not in dedup or rank>dedup[email][0]: dedup[email]=(rank,age,v,lang)
    fields=['age','knowledge','literacy','clarity','importance','trust','review_increase','prior_use','education']
    records=[]
    for (complete,i),age,v,lang in sorted(dedup.values(),key=lambda x:x[0][1]):
        if not complete: continue
        scores=[int(v[j]) for j in (3,4,6,7,8,9)]
        if not all(1<=x<=5 for x in scores): raise ValueError('invalid score')
        if v[2] not in ('Иә','Жоқ','Да','Нет'): raise ValueError('invalid use')
        education={'Жоғары білім':'higher','Высшее':'higher','Орта білім':'secondary','Среднее':'secondary','Орта арнаулы білім':'vocational','Среднее специальное':'vocational'}[v[1]]
        records.append([age,*scores,int(v[2] in ('Иә','Да')),education])
    (ROOT/'data/processed').mkdir(parents=True,exist_ok=True);(ROOT/'results').mkdir(exist_ok=True)
    with (ROOT/'data/processed/survey_responses.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(records)
    audit={'submissions':total,'unique_emails':len(dedup),'eligible':len(records),'duplicates':total-len(dedup),'incomplete_unique':len(dedup)-len(records)}
    (ROOT/'results/cleaning_audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(audit)

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python -m src.prepare_data /path/to/survey.xlsx')
    main(sys.argv[1])
