# (kor) METAL GEAR SOLID V: THE PHANTOM PAIN

METAL GEAR SOLID V: THE PHANTOM PAIN(메탈기어 솔리드 V: 더 팬텀 페인, Steam) 비공식 한국어 패치입니다. 컷신과 무전, 카세트테이프, 병사 대화의 자막과 메뉴, 임무, 도움말, 무기와 장비 설명을 번역했습니다(고유 문장: 자막 14,295개, 메뉴 12,355개).

**[패치 내려받기 (v1.1)](MGSV_TPP_Korean_Patch_v1.1.zip)** (열린 화면에서 "Download raw file"을 누르세요)

v1.0을 설치했다면 복원하지 않고 그 위에 v1.1을 바로 설치하면 됩니다. 바뀐 점은 [버전 이력](#버전-이력)에 있습니다.

![한국어 제목 화면](images/title.jpg)
![컷신 자막](images/subtitle.jpg)
![여는 인용문](images/quote.jpg)
![장소 자막](images/outerheaven.jpg)
![설정 메뉴](images/settings.jpg)

## 설치
1. 게임을 종료합니다.
2. Steam 라이브러리에서 게임 우클릭 > 관리 > "로컬 파일 탐색"으로 게임 폴더(`MGS_TPP`)를 열고, 그곳에 압축을 풉니다.
3. `MGSV_TPP_Korean_Patch.exe`를 실행하고 "한국어 패치 설치"를 누릅니다.

   ![한국어 패치 설치 프로그램](images/installer.png)

   "Windows의 PC 보호" 창이 뜨면 "추가 정보 > 실행"을 누릅니다. 서명이 없는 프로그램이라 나오는 경고입니다.
4. Steam에서 게임을 실행합니다. 게임 언어가 영어나 일본어일 때 한국어로 나옵니다. 다른 언어라면 타이틀 메뉴의 `설정 > 표시 설정`에서 영어나 일본어로 바꾸세요.
5. **자막을 켭니다.** 게임의 `설정 > 표시 설정 > 자막 표시`를 **"있음"**으로 두세요. "없음"이면 자막이 나오지 않고, "외국어만"이면 일부 대사만 나옵니다.

   ![설정 > 표시 설정 > 자막 표시](images/subtitle_option.jpg)

## 문제가 생기면
- **자막 글자가 깨지거나**(`ë ì´ ìž`처럼 나옴) **게임오버 화면에 글자가 없을 때**: v1.0의 문제입니다. v1.1을 설치하세요.
- **예전에 다른 한글패치를 설치했다면**: Steam에서 "게임 파일 무결성 검사"를 한 뒤 설치하세요. 그래도 튕기면 Issues에 스크린샷과 함께 알려 주세요.
- **바이러스로 차단될 때**: 일부 백신이 이 설치기를 탐지합니다([VirusTotal](https://www.virustotal.com/gui/file/00adb733b6aa4920e47fe5c07a2345251bcc8bd07f0764f3fef57c75d30da1f5) v1.0 기준 53개 중 11개, 2026-12-31). 오탐으로 보고 있으며, 백신 회사가 이유를 밝힌 것은 아니지만 다음 때문으로 추정합니다.
  - 제작자를 증명하는 유료 코드 서명이 없습니다.
  - exe 안에 약 6MB의 압축된 번역 데이터가 들어 있어, 내용을 숨긴 프로그램처럼 보일 수 있습니다.
  - 다른 프로그램(게임)의 파일을 고칩니다. 한글패치라면 필요한 동작입니다.
  - 새로 나온 파일이라 사용 기록이 적습니다. 탐지명에도 AI나 기계 학습으로 추정했다는 표시(`ML`, `Static AI`)가 여럿 있습니다.

  설치기가 하는 일은 공개된 소스 [`tools/Installer.cs`](tools/Installer.cs)에 모두 적혀 있습니다. 직접 컴파일해 배포한 exe와 해시를 비교할 수도 있습니다(아래 "exe가 걱정된다면" 참고).

## 온라인 기능
이 패치는 게임 파일(`.dat`)을 고칩니다. 실행 파일은 고치지 않습니다. 이 게임은 켤 때마다 코나미 서버에 접속하므로, 고친 파일을 쓴 상태로 접속하게 됩니다. FOB나 METAL GEAR ONLINE에서 문제가 생기지 않는다고 보장할 수 없습니다. 걱정된다면 온라인으로 즐기기 전에 원본으로 복원하세요.

## 백신이 자꾸 막을 때
일부 백신이 서명 없는 설치기를 오진해 막거나 지울 수 있습니다. 먼저 백신의 **보호 기록에서 이 파일을 "허용" 또는 "복원"**한 뒤 다시 실행해 보세요. 그래도 자꾸 막으면, 내려받은 **`MGSV_TPP_Korean_Patch.exe` 파일 하나만** 예외로 둘 수 있습니다(**마지막 방법**). 백신 전체를 끄지는 마세요.

1. 검색에 **"Windows 보안"**을 쳐서 엽니다.
2. **"바이러스 및 위협 방지"**를 누르고, "바이러스 및 위협 방지 설정" 아래의 **"설정 관리"**를 누릅니다.
3. 맨 아래 **"제외"**에서 **"제외 추가 또는 제거"**를 누릅니다. "예"가 뜨면 누릅니다.
4. **"제외 추가 > 파일"**을 누르고, 내려받은 **`MGSV_TPP_Korean_Patch.exe`**를 고릅니다.

설치기는 한 번만 실행하므로, 설치가 끝나면 이 예외는 지워도 됩니다. 설치기가 하는 일은 공개된 소스 [`tools/Installer.cs`](tools/Installer.cs)에 모두 적혀 있습니다.

> 예외로 둔 파일은 백신이 검사하지 않습니다. 백신 전체를 끄지는 마세요.

## exe가 걱정된다면
소스는 [`tools/Installer.cs`](tools/Installer.cs) 파일 하나이고, 배포한 exe가 그 소스에서 나왔는지 직접 확인할 수 있습니다.

| 코드 | 하는 일 |
|---|---|
| `Find()` | 압축을 푼 위치와 Steam 라이브러리에서 게임 폴더를 찾음 (레지스트리는 Steam 설치 경로를 **읽기만** 함) |
| `Install()` | `master` 폴더의 `data1.dat`, `0/00.dat`, `chunk0`, `chunk2`, `chunk3`, `chunk4.dat` 끝에 고친 항목을 덧붙이고 맨 앞 목차를 고침. 고친 항목은 한국어 자막과 메뉴, 한글을 넣은 글꼴, 글자 스타일 표(v1.1), 영어 설정에서 자막을 바르게 읽게 하는 게임 스크립트 한 줄(v1.1) |
| `Restore()` | 목차를 되돌리고 덧붙인 부분을 잘라내 설치하기 전 상태로 만듦 |

- 목차와 고칠 항목의 SHA-1을 확인하고, 하나라도 맞지 않으면 아무것도 바꾸지 않습니다. 되돌리는 데 필요한 내용은 게임 폴더의 `KoreanPatch_undo.bin`에 적어 둡니다.
- 인터넷 접속, 레지스트리 쓰기, 시작 프로그램 등록, 관리자 권한 요구가 없습니다.
- 게임 폴더에만 씁니다. 예외로, 명령줄(`/install`, `/restore`)로 실행해 실패하면 임시 폴더에 `mgsv_ko_error.txt`를 남깁니다.

### 받은 파일 확인하기
| 파일 | MD5 | SHA-256 |
|---|---|---|
| `MGSV_TPP_Korean_Patch_v1.1.zip` | <!--zip:md5-->`78e6af66fde0c26dc2e63438f783ded7`<!--/--> | <!--zip:sha256-->`45a33fe7345291938acbdc0d7310ae7ab9c78f7dbff0dc92ba8feb0052c1fd44`<!--/--> |
| `MGSV_TPP_Korean_Patch.exe` | <!--exe:md5-->`b2cc22b28f97e8f821dd70223166511c`<!--/--> | <!--exe:sha256-->`c4e7398c0dcfe6cbdecf89f58fa6568d4a75312dd9f1204020b566ca32a51224`<!--/--> |
| `work/payload.bin` | <!--payload:md5-->`a9775ee3cc902a2ed221fa203a8ef8eb`<!--/--> | <!--payload:sha256-->`d25eeab1fac4d76e857c6c702407e8f4d3c7f7fc69135d609a43702b17011d63`<!--/--> |

### 직접 컴파일해서 비교하기
저장소를 내려받아 `compile.bat`을 실행하면 Windows에 들어 있는 C# 컴파일러로 `build\MGSV_TPP_Korean_Patch.exe`를 만들고 해시를 보여 줍니다. 빌드 시각과 컴파일러가 넣는 무작위 ID를 고정하므로 같은 컴파일러라면 값이 같습니다. 컴파일러 버전이 다르면 값은 다를 수 있지만 기능은 같습니다.

## 제거
설치기에서 "원본으로 복원"을 누릅니다. 세이브 파일은 건드리지 않습니다.

## 알아두기
- 2026년 12월 현재 Steam판(1.15)에서 만들었습니다. 파일이 다른 버전에는 설치되지 않습니다.
- 설치하면 게임 용량이 약 24MB 늘어납니다.
- 게임에서는 제목 화면, 설정 메뉴, 여는 영상, 병원 복도의 자막과 게임오버 화면까지 확인했습니다. 복도 자막과 게임오버 화면은 영어와 일본어 설정에서 모두 봤습니다. **병원 뒤의 미션, 무전, 카세트테이프, 마더 베이스는 아직 게임에서 확인하지 못했습니다.** 잘리거나 어색한 글자는 Issues에 스크린샷으로 알려 주세요.
- 제작진 이름, 노래 제목, 총기와 장비의 제품명, 엠블럼에 새기는 글자, 그림 속 글자, 음성은 원래 그대로입니다.
- 처음에 적는 플레이어 이름은 게임의 제한 때문에 영문자만 쓸 수 있습니다. 한글은 입력되지 않습니다.
- 이름처럼 변하는 말 뒤의 조사는 "은(는)", "(으)로"로 나올 수 있습니다.
- 번역과 교차 검토는 Claude로 했으며 사람이 전체를 감수하지는 않았습니다.

## 버전 이력
### v1.1 (2027-01-01)
- 게임 언어가 영어일 때 자막 글자가 깨지던 문제를 고쳤습니다. 이제 영어와 일본어 설정 모두에서 한국어 자막이 나옵니다.
- 게임오버 화면의 "체크포인트에서 계속하기" 같은 메뉴 글자가 나오지 않던 문제를 고쳤습니다. 한글이 없는 글꼴을 쓰던 글자 스타일 55개를 모두 고쳤으므로, 같은 원인으로 글자가 빠질 수 있던 다른 화면에도 적용됩니다.

### v1.0 (2026-12-31)
- 첫 공개

## 저장소 구성
- `GLOSSARY.md`: 용어집, 인물별 말투, 번역 지침
- `work/`: 번역문(`ko.tsv`, `ko_jaonly.tsv`), 음성 이름(`names.txt`), 설치기에 넣는 데이터(`payload.bin`). 원문은 올리지 않습니다.
- `tr/`: 번역자와 검토자에게 준 지시(`AGENT.md`, `REVIEW.md`)
- `tools/`: 추출, 빌드, 검수 도구와 설치기 소스
- `compile.bat`: exe를 직접 컴파일
- [`PROMPTS.md`](PROMPTS.md): 만든 방법과 다시 만드는 방법

## 글꼴과 권리
한글은 Noto Sans KR입니다([SIL Open Font License 1.1](NOTO_LICENSE.txt)). 굵기와 크기는 게임의 영문 글꼴에 맞췄습니다. 게임의 원래 글자는 사용자의 게임 파일에 있는 것을 그대로 쓰며 이 패치에 들어 있지 않습니다. 게임 원본 파일도 들어 있지 않으므로 정품 게임이 필요합니다. METAL GEAR SOLID는 소유자의 상표이며 이 패치와 관련이 없습니다.

## 한국어 패치 목록
| 게임 | 한글 이름 | 공개한 날 | 최근 수정 |
|---|---|---|---|
| [Super Mega Baseball 4](https://github.com/moonhosang/kor-Super-Mega-Baseball-4) | 슈퍼 메가 베이스볼 4 | 2026-12-29 |  |
| [Field of Glory II](https://github.com/moonhosang/kor-Field-of-Glory-2) | 필드 오브 글로리 2 | 2026-12-30 |  |
| [Field of Glory II: Medieval](https://github.com/moonhosang/kor-Field-of-Glory-2-Medieval) | 필드 오브 글로리 2: 미디블 | 2026-12-30 |  |
| [Sengoku Jidai](https://github.com/moonhosang/kor-Sengoku-Jidai) | 전국시대 - 필드 오브 글로리 | 2026-12-30 |  |
| [Sonic Adventure DX](https://github.com/moonhosang/kor-Sonic-Adventure-DX) | 소닉 어드벤처 DX | 2026-12-30 |  |
| [Wizardry 8](https://github.com/moonhosang/kor-Wizardry-8) | 위저드리 8 | 2026-12-31 |  |
| [Stranger of Sword City](https://github.com/moonhosang/kor-Stranger-of-Sword-City) | 스트레인저 오브 소드 시티 | 2026-12-31 |  |
| [Mordheim: City of the Damned](https://github.com/moonhosang/kor-Mordheim) | 모드하임: 저주받은 자들의 도시 | 2026-12-31 |  |
| [METAL GEAR SOLID V: THE PHANTOM PAIN](https://github.com/moonhosang/kor-Metal-Gear-Solid-V) | 메탈기어 솔리드 V: 더 팬텀 페인 | 2026-12-31 | 2027-01-01 (v1.1) |
| [Warhammer: Vermintide 2](https://github.com/moonhosang/kor-Warhammer-Vermintide-2) | 워해머: 버민타이드 2 | 2026-12-31 | 2027-01-02 (v1.2.12) |
| [Heroes of Might & Magic III - HD Edition](https://github.com/moonhosang/kor-Heroes-3-HD) | 히어로즈 오브 마이트 앤 매직 3 HD | 2027-01-01 |  |
| [Mary Skelter Finale](https://github.com/moonhosang/kor-Mary-Skelter-Finale) | 신옥탑 메리스켈터 Finale | 2027-01-02 |  |
| [XenoShyft](https://github.com/moonhosang/kor-XenoShyft) | 제노쉬프트 | 2027-01-02 |  |
| [Heroes of Might and Magic III](https://github.com/moonhosang/kor-Heroes-of-Might-and-Magic-III) | 히어로즈 오브 마이트 앤 매직 III | 2027-01-02 |  |
| [Fell Seal: Arbiter's Mark](https://github.com/moonhosang/kor-Fell-Seal-Arbiters-Mark) | 펠 씰: 아비터의 표식 | 2027-01-03 |  |
| [The Witcher Adventure Game](https://github.com/moonhosang/kor-The-Witcher-Adventure-Game) | 위쳐 어드벤처 게임 | 2027-01-03 |  |
