"""dump 결과에서 영어 자막을 모아 work/eng.pkl로. {파일: {음성 번호: 항목}}"""
import sys, glob, pickle; sys.path.insert(0, 'tools'); import fox
o = {}
for p in glob.glob('work/dump_*.pkl'):
    for n, h, nm, d in pickle.load(open(p, 'rb')):
        if d[0] in (0x12, 0x13, 0x1b) and d[1] == 1: o.setdefault(nm or hex(h), {}).update({x['id']: x for x in fox.subp_read(d)})
pickle.dump(o, open('work/eng.pkl', 'wb')); a = {i for v in o.values() for i in v}; print(len(o), '파일', len(a), '대사')
