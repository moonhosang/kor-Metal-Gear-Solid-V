# 이 패치를 만든 방법

Claude Code(Claude Opus 5.6)로 만들었습니다.

## A. 번역문으로 다시 만들기
1. Python 3.12에서 `pip install -r requirements.txt`. `NotoSansKR-VF.ttf`가 `C:\Windows\Fonts`에 있어야 합니다.
2. `tools/dump.py`와 `tools/build.py`의 `G`를 원본 게임의 `master` 경로로 고칩니다. 설치된 패치는 먼저 복원합니다.
3. 저장소 폴더에서 차례로 실행합니다. 원문 추출 결과는 `work/`와 `tr/`에 생기며 저장소에는 올리지 않습니다.
   ```
   python -X utf8 tools/dump.py data1.dat 0 1        # 0/00.dat, chunk0, chunk2, chunk3, chunk4.dat도 같은 방식으로
   python -X utf8 tools/engidx.py
   python -X utf8 tools/pairs.py
   python -X utf8 tools/split.py
   python -X utf8 tools/build.py
   python -X utf8 tools/pack.py
   ```
   `split.py`가 매기는 번호는 되찾은 음성 이름(`work/names.txt`)의 순서를 따르며 `ko.tsv`의 번호와 같습니다.
4. `compile.bat`으로 exe를 만듭니다.

## B. 처음부터 번역하기
1. 영어와 일본어 원문을 짝지어, 음성 이름순으로 자막 10묶음과 메뉴 7묶음으로 나눕니다. 음성 이름은 해시로만 남아 있어, 게임 안의 다른 이름과 규칙으로 추정한 이름을 해시와 대조해 절반쯤 되찾았습니다.
2. 먼저 인물별 말투와 용어를 `GLOSSARY.md`로 정합니다. 마른 군인의 말, 긴 침묵, 진지한 얼굴의 유머를 살리고, 반전은 원문보다 앞서 드러내지 않습니다.
3. 묶음마다 작업자를 두고 동시에 번역합니다([`tr/AGENT.md`](tr/AGENT.md)). `tools/qa.py`로 빠짐, 시간 구분 표시, 꼬리표를 검사합니다.
4. `tools/unify.py`가 묶음끼리 갈린 표기를 통일합니다. 같은 대사가 컷신 전체를 묶은 줄과 낱줄에 모두 있으면 `tools/align.py`가 앞뒤 흐름을 보고 옮긴 묶은 줄에 맞춥니다.
5. 다른 작업자가 전체를 원문과 다시 대조합니다([`tr/REVIEW.md`](tr/REVIEW.md)). 고친 줄을 덮어 `work/ko.tsv`를 만듭니다.

## 기술 메모
- 큰 `.dat` 파일(최대 3.2GB)은 다시 쓰지 않습니다. 바꾼 항목을 끝에 덧붙이고 목차의 위치 8바이트씩만 고칩니다. 복원은 목차를 되돌리고 파일을 원래 길이로 자르는 것으로 끝납니다.
- 메뉴 글은 `.lng/.lng2`(UTF-8), 자막은 `.subp`입니다. 자막의 `$`는 시간이 나뉘는 자리라 개수를 지켜야 합니다. 영어판과 일본어판의 시각은 거의 모두 같아서 같은 번역을 두 언어 자리에 넣었습니다. 영어판은 빈칸이고 일본어판에만 있는 대사 185개는 `work/ko_jaonly.tsv`에 따로 있습니다.
- `%s`, `%d`의 순서가 영어와 일본어에서 다른 문장은 일본어 자리에 순서를 바꾼 문장을 넣습니다(`build.py`의 `jpform`).
- 글꼴(`.ffnt`)은 1비트 글자 그림 여덟 겹을 한 텍스처에 겹쳐 둔 형식입니다. 텍스처를 1024x1024로 늘려, 원래 글자는 제자리에 두고 빈 곳에 한글 2,350자를 그렸습니다.
- `payload.bin`에는 원본과 다른 부분만 들어 있습니다. 원래 내용은 설치할 때 사용자의 게임 파일에서 복사합니다.
