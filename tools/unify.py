"""tr/out(묶음별 번역)을 합치고 표기를 통일해 work/ko.tsv로 만든다. 검토에서 나온 수정(tr/fix/*.tsv)을 마지막에 덮는다."""
import re, glob, collections
JO = {'은': '는', '이': '가', '을': '를', '과': '와', '으로': '로', '이나': '나', '이라': '라', '이다': '다', '아': '야'}; JR = {v: k for k, v in JO.items()}
def swap(t, old, new):
    """old를 new로 바꾸고 받침이 달라지면 바로 뒤의 조사를 고친다"""
    def bat(w): c = (ord(w[-1]) - 0xAC00) % 28 if '가' <= w[-1] <= '힣' else 0; return c
    def f(m):
        w, j = new, m.group(1) or ''
        a, b = bat(m.group(0)[:len(m.group(0)) - len(j)]), bat(new)
        if j and bool(a) != bool(b): j = (JR if b else JO).get(j, j)
        if j == '으로' and b == 8: j = '로'
        return w + j
    return re.sub(rf'(?:{old})((?:으로|로|은|는|이나|나|이라|라|을|를|과|와|가|이)(?![가-힣]))?', f, t)
ALL = [('라마르? 하테|라마르 카아테', '라마르 카테'), ('야호 [오우]부', '야코 오부'), ('스마세이', '스마세'), ('세락', '세라크'), ('쿵겡가', '쿤겡가'), ('사크라 이|사흐라 에', '사흐라 이'), ('와흐 신드', '와크 신드'), ('와크 신드 막사', '와크 신드 병영'), ('두슈만', '두시만'),
       ('(?<!그)관다이', '그완다이'), ('(?<!키)콩고어', '키콩고어'), ('민족정화충', '민족 정화충'), ('민족해방충', '민족 해방충'), ('응굼바 공업 지대', '응굼바 공업 단지'), ('바이카운트', '자작'), ('밀매업자|인신매매업자', '인신매매범'), ('중장갑병', '중장갑 보병'), ('온라인 보유분', '온라인 보관함'),
       ('PF 등급', 'PF 레이팅'), ('첩보 등급', '첩보 레이팅'), ('첩보 점수', '첩보 포인트'), ('공중 지휘소|공중 사령부', '공중 사령실'), ('신호 수류탄', '신호탄'), ('빌라가아나', '빌라가나'), ('(?<=[영콩])(영어|고어)종', r'\1 종'), ('파충류 포드', '렙타일 포드'), ('기밀 파일', '첩보 파일'), ('재칼', '자칼')]
IF = [(r'[Ii]ntel file|INTEL FILE', '정보 파일', '첩보 파일'), (r'[Ss]ickbay|SICKBAY', '진료소', '의무실'), (r'Philosophers', '철학자들', '현자들'), (r'[Gg]unship|GUNSHIP', '전투 헬기|건십', '공격 헬기'), (r'[Ll]oadout|LOADOUT', '장비 구성', '로드아웃')]
FIX = {23986: '배신자의 행렬', 23917: '접촉', 23882: '지원을 끊어라', 23869: '흔적을 쫓아', 24018: '끝없는 대리전', 24016: '공용어', 23932: '칠흑', 24013: '[TOTAL STEALTH] 울타리 너머', 24020: '[EXTREME] 침묵의 장막', 25123: '코드네임', 22587: '뒤로',
       20194: '<I=G=NUMBER_1><I=C=pg-col-ddweapon| 리플렉스 대항 연구>', 20310: '<I=G=NUMBER_1><I=C=pg-col-ddweapon| 해역 봉쇄>', 20566: '<I=G=NUMBER_1><I=C=pg-col-ddweapon| 기계 경비>', 20484: '<I=C=cmn-col-special|PF 레이팅이> ⏎[%s]<I=C=cmn-col-special|에서> [%s]<I=C=cmn-col-special|(으)로 올랐습니다!>',
       25266: '침투자가 사라졌습니다.⏎FOB 방어를 중지합니다.', 23095: '바탕 색상을 바꿉니다.', 23044: '바탕 색상을 바꿉니다.'}
def period(a, x):
    """줄바꿈 앞에서 문장이 끝났는데 마침표가 빠진 자리를 채운다(원문의 문장 수가 더 많을 때만)"""
    S = lambda t: len(re.findall(r'[.!?]+(?=[\s⏎"”\']|$)', t))
    while S(a) > S(x):
        y = re.sub(r'((?:[니했였았었한이있없된간난른긴쓴든온준]다|이야|예요|에요|어요|아요|거야|군|습니까))⏎(?!보니|고 |는 |며 |면 |지만|시피)', r'\1.⏎', x, count=1)
        if y == x: break
        x = y
    return x
def rows(p): return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
if __name__ == '__main__':
    I = {}; O = {}; c = collections.Counter()
    for p in sorted(glob.glob('tr/in/*.tsv')): I.update({int(r[0]): r for r in rows(p)})
    for p in sorted(glob.glob('tr/out/[sm][0-9][0-9].tsv')): O.update({int(r[0]): r[1] for r in rows(p) if len(r) == 2})
    for n, k in O.items():
        en = I[n][3]; b = k
        for a, x in ALL:
            if '\\1' in x: k = re.sub('(영어|키콩고어|파슈토어|헝가리어)종', r'\1 종', k)
            else: k = swap(k, a, x)
        for e, a, x in IF:
            if re.search(e, en): k = swap(k, a, x)
        if I[n][1] in ('tpp_tips', 'tpp_tutorial', 'tpp_weapon', 'tpp_tips_info') and n >= 25499: k = k.replace('보조 무기', '지원 무기').replace('부무기', '보조 무기')
        k = k.replace('[HINT]', '[힌트]').replace('[HELP]', '[도움말]')
        k = re.sub(r'(하십시오|하세요)\.', lambda m: m.group(0), k)
        if I[n][1].startswith('tpp_') and re.match(r'Select [a-z ()A-Z]+\.$', en): k = re.sub(r'선택하십시오\.$', '선택합니다.', k)
        k = k.replace('…', '...').replace('전술 버디', '택티컬 버디')
        if not I[n][1].startswith('tpp_') and n <= 14295 and en.count('$') == k.count('$'):          # 자막 마침표를 원문에 맞춘다
            E = en.split('$'); K = k.split('$')
            for i, (a, x) in enumerate(zip(E, K)):
                a = a.rstrip(' ⏎'); y = x.rstrip(' ⏎')
                if y and '가' <= y[-1] <= '힣' and a and a[-1] in '.?!': K[i] = y + ('...' if a.endswith('...') else '.' if a[-1] == '?' and y[-1] == '다' else a[-1]) + x[len(y):]
            k = '$'.join(K)
        if k != b: c['통일'] += 1
        O[n] = k
    for n, k in FIX.items(): O[n] = k
    for p in sorted(glob.glob('tr/fix/*.tsv')):
        for r in rows(p):
            if len(r) == 2 and int(r[0]) in I: O[int(r[0])] = r[1]; c[p] += 1
            else: print('무시', p, r[:2])
    import align, os; A = align.align(I, O); c['묶은 대사에 맞춤'] = len(A)
    if os.path.isdir('tr'): open('tr/align.log', 'w', encoding='utf-8').write(''.join(f'{n}\t{a}\t{b}\n' for n, a, b in A))
    for n, k in O.items():                                      # 문장 부호는 검토 수정까지 덮은 뒤에 통일
        en = I[n][3]
        if n <= 14295: k = '$'.join(period(a, x) for a, x in zip(en.split('$'), k.split('$'))) if en.count('$') == k.count('$') else k
        if n <= 14295 and I[n][1] in ('ocelot', 'miller', 'snak') and 'D-독' in k and re.search(r'(?<!Diamond )\bDD\b', en) and 'D-Dog' not in en: k = swap(k, 'D-독', 'DD')
        if re.search(r'[Mm]ission [Cc]omplete', en): k = k.replace('임무 완료', '미션 완료')
        for a, x in (('핵 실험', '핵실험'), ('비데 홀로니', '비데에 홀로니'), ('센스가 좋군', '좋은 센스다'), ('유통망', '물류망'), ('거치 기관총', '기관총좌'), ('SIDE OPS LIST', '사이드 옵스 목록')): k = swap(k, a, x)
        for a, x in (('부지휘관', '부관'), ('통신 설비', '통신 장비'), ('필름 통', '필름통'), ('플래시 라이트', '플래시라이트'), ('고정 화기', '고정 병기'), ('FOB 증축', 'FOB 확장')): k = swap(k, a, x)
        if re.search('[Cc]olonel', en): k = swap(k, '대대장', '대령')
        if n > 14295: k = swap(k.replace('수주', '수락'), '첩보반 대원', '첩보반 스태프'); k = re.sub(r'주무기 ?\(BACK\)', '주무기(등)', re.sub(r'주무기 ?\(HIP\)', '주무기(허리)', k))
        k = re.sub('[‘’]', "'", re.sub('[“”]', '"', k)).replace('…', '...'); k = re.sub(r'\.{4,}', '...', k); O[n] = k.replace('두시만만', '두시만 놈들만').replace('저격소총', '저격 소총').replace('돌격소총', '돌격 소총')
    open('work/ko.tsv', 'w', encoding='utf-8', newline='\n').write(''.join(f'{n}\t{O[n]}\n' for n in sorted(O))); print(len(O), '/', len(I), dict(c))
