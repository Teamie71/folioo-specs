# Folioo 기획 문서

**업데이트별 전체 계획과 기능별 상세 명세를 나누어 관리하는 레포.**

원문 작성은 Notion·Figma·Markdown, 문서별 최신 승인본과 변경 이력은 GitHub에서 관리.

- **현재 확정 기획**: 각 문서의 `main` 최신본. 변경 PR이 병합되면 해당 문서의 기준도 갱신.
- **검토 중인 변경**: 열린 PR의 문서와 변경 내용. 승인본과 구분.
- **문서 관계**: PRD는 목적·범위, IA는 구조, 공통 정책은 적용 원칙의 기준. 기능명세는 이를 구체화하고 화면 설명·와이어프레임은 같은 기능명세에 연결. 기능별 예외는 명시·승인된 범위에 적용. 같은 조건의 문서가 충돌하면 적용 범위와 버전을 확인한 뒤 기획 담당자에게 확인.

## 기획 문서 읽는 순서

1. [업데이트 색인](registry/updates.json)에서 대상 업데이트의 PRD·IA를 찾아 목적·범위와 기능·화면 구조 확인. IA가 없는 업데이트는 IA 변경이 없는 업데이트이므로 그 이전 업데이트 중 가장 최신 IA 기준.
2. [기능 색인](registry/features.json)에서 기능의 `spec.md`로 이동. 명세 상단의 상위 기획·관련 문서 링크와 상세 요구사항 확인. 색인의 `status`가 `deprecated`인 기능은 폐기된 기능이며, 문서 상단에 폐기 업데이트와 대체 기능 표시.
3. 기능별 품질 평가 기준은 기능명세 상단의 Quality Rubric 링크에서 확인. 화면 동작은 `screen-description.md`, 화면 이미지와 Figma 원문 위치는 `assets/wireframes/`·`wireframe.json`에서 확인. 기능 전용 정책은 기능 폴더의 `policies/`, 여러 기능에 공통으로 적용되는 정책은 루트 `policies/` 참조.
4. 기획 결정의 이유는 `decisions/<FEAT-ID>.md`에서 확인. 기록이 없는 결정도 있음.

여러 기능이 함께 쓰는 공통 화면·요소도 하나의 기능으로 등록되어 있어 같은 방법으로 조회.

## 변경 내역 보기

맡은 기능의 변경은 GitHub에서 기능 폴더 `features/<FEAT-ID>/`의 History(커밋 기록)로 확인. 파일 하나의 변경만 볼 때는 해당 파일의 History 사용. 커밋마다 연결된 PR과 변경 전후 차이 확인 가능. 결정 기록의 변경은 `decisions/<FEAT-ID>.md`의 History에서 확인.

커밋·PR 제목 앞의 유형으로 기획 내용이 바뀐 변경만 골라 확인.

| 유형 | 뜻 | 확인 필요 |
| --- | --- | --- |
| `✨ add` | 기획 내용 추가 | 확인 |
| `✏️ change` | 기획 내용 변경 | 확인 |
| `🩹 fix` | 기획 오류 정정 | 확인 |
| `🔍 clarify` | 기획 표현 명확화 | 확인. 만들 것은 그대로이며 이해가 맞는지 확인 |
| `📌 decision` | 결정 기록 추가·수정 | 결정 이유가 필요할 때 확인 |
| `🔧 chore` | 레포 관리 (구조·기록 방식·링크·색인, 기획 변경에 따른 출처·버전 기록 등) | 확인하지 않아도 됨. 기획 내용 변경 없음 |

- PR 목록에서 기능 라벨로 필터하면 해당 기능의 기획 문서가 바뀐 PR만 모아서 조회. 라벨 도입 이전 PR에는 라벨이 없으므로 전체 변경은 History로 확인. 대체 관계에 있는 기능은 같은 라벨 사용.
- 업데이트 단위로 기능별 변경을 볼 때는 업데이트 `manifest.json`의 `features[]`와 각 `changes[]`의 요약·PR 확인.
- 특정 시점의 파일은 변경 PR의 병합 커밋(변경 후)과 병합 직전 커밋(변경 전)에서 조회. 현재 파일을 과거 내용으로 간주하지 않음.

## 폴더와 파일

업데이트별 PRD·IA는 업데이트 폴더에 따로 보관하고, 같은 기능의 상세 문서는 업데이트가 바뀌어도 고정된 기능 폴더에서 계속 갱신.

```text
folioo-specs/
├── updates/                                 # 업데이트별 전체 계획
│   └── <UPD-ID>/
│       ├── PRD.md                           # 업데이트 전체 기획
│       ├── IA.md                            # IA 구조와 Figma 연결 (IA 변경이 있는 업데이트만)
│       ├── manifest.json                    # 원문, 적용 기능·계승 출처, 기능별 변경과 PR
│       └── assets/
│           ├── ia.png                       # IA 전체 이미지
│           └── prd/
│               └── <image-name>.png         # PRD 본문 첨부 이미지
├── features/                                # 기능별 상세 문서
│   └── <FEAT-ID>/
│       ├── spec.md                          # 기능 개요·관련 문서·기능명세
│       ├── quality-rubric.md                # 기능별 품질 평가 기준
│       ├── screen-description.md            # 화면 설명·정책·예외
│       ├── wireframe.json                   # Figma 화면설계서 위치·버전과 화면 이미지 경로
│       ├── elements.json                    # 화면요소 참조 ID와 버전별 원문 번호
│       ├── manifest.json                    # 원문 출처·수집 정보와 상위 기획 연결
│       ├── policies/
│       │   └── <policy-name>.md             # 기능 전용 정책
│       └── assets/
│           ├── data/
│           │   └── <data-name>.csv          # 참고 데이터
│           └── wireframes/
│               ├── <SCR-ID>.png             # 화면 이미지 (최신 화면설계서 버전)
│               ├── <SCR-ID>-<state-name>.png  # 보조 상태·모달 이미지
│               ├── <SCR-ID>-v<버전>.png     # 이전 화면설계서 버전 번호를 참조하는 화면 이미지
│               ├── overview.png             # 기능 Section 전체 이미지
│               └── <section-name>/
│                   └── overview.png         # 여러 Section을 쓰는 기능의 Section별 전체 이미지
├── policies/                                # 여러 기능에 공통으로 적용되는 정책
│   └── <policy-name>.md
├── decisions/                               # 기능별 결정 내용과 이유
│   └── <FEAT-ID>.md
├── registry/                                # ID와 파일 위치 색인
│   ├── updates.json                         # 업데이트와 PRD·IA 위치
│   ├── features.json                        # 기능 ID·상태·위치
│   ├── screens.json                         # 화면 ID와 위치
│   └── documents.json                       # 문서 ID와 위치
├── scripts/
│   ├── check_specs.py                       # 기획 정합성 검사 (읽기 전용)
│   └── check_commits.py                     # PR 커밋·브랜치·제목 규칙 검사 (읽기 전용)
├── .github/
│   └── workflows/
│       ├── check-specs.yml                  # PR·main 정합성 검사, PR 커밋 규칙 검사 실행
│       └── webhook-notify.yml               # 작업 브랜치 커밋·PR 생성·머지 웹후크 알림 (chore 제외)
├── README.md                                # 레포 소개와 문서 탐색
├── AGENTS.md                                # 문서 편집·관리·커밋·PR 기준
├── .coderabbit.yaml                         # CodeRabbit 설정
└── .gitignore                               # 로컬 파일 제외 규칙
```

문서 찾기: [업데이트 색인](registry/updates.json) · [기능 색인](registry/features.json) · [화면 색인](registry/screens.json) · [문서 색인](registry/documents.json)

<details>
<summary>파일별 상세 내용</summary>

### 업데이트 폴더: updates/&lt;UPD-ID&gt;/

| 파일 | 내용 |
| --- | --- |
| `PRD.md` | 업데이트 전체 기획 |
| `IA.md` | IA 텍스트 구조와 Figma 원문 연결 |
| `manifest.json` | 원문·수집 정보, 적용 기능·계승 출처, 기능별 변경 요약·대상 문서·변경 전후 버전·PR |
| `assets/ia.png` | Figma IA 전체 이미지 |
| `assets/prd/` | PRD 본문에 첨부한 이미지 |

### 기능 폴더: features/&lt;FEAT-ID&gt;/

| 파일 | 내용 |
| --- | --- |
| `spec.md` | 상단의 기능 개요·상위 기획·관련 문서 링크와 상세 요구사항 |
| `quality-rubric.md` | 기능별 품질 평가 기준. 기능명세의 요구사항을 평가하기 위한 기준 |
| `screen-description.md` | 화면 설명·정책·예외와 화면요소 참조 ID |
| `wireframe.json` | Figma 파일·페이지·기능 Section·화면 Frame·화면설계서 버전과 이미지 경로. `screens[]`는 최신 화면, 여러 버전이 반영된 기능의 이전 버전 화면은 `previous_versions[]` |
| `elements.json` | 화면 설명에서 참조하는 화면요소의 요소 키·버전별 원문 번호·설명 출처 버전·삭제·대체 상태 |
| `manifest.json` | 원문 출처·수집 정보, 문서별 버전, 관련 파일, 상위 PRD·IA·공통 정책 연결 |
| `policies/<policy-name>.md` | 기능 전용 정책 |
| `assets/data/` | 스프레드시트·CSV 등 참고 데이터 |
| `assets/wireframes/` | 화면·보조 상태·Section 전체 PNG |

### 공통 문서

| 경로 | 내용 |
| --- | --- |
| `policies/<policy-name>.md` | 여러 기능이 함께 참조하는 공통 정책 |
| `decisions/<FEAT-ID>.md` | 해당 기능의 결정별 내용·이유·근거 자료·적용 대상·대안·결정일·대체 관계 |

</details>

## ID와 버전 읽기

| ID | 식별 대상 |
| --- | --- |
| `UPD-<번호>` | 하나의 서비스 업데이트와 해당 계획. 번호는 업데이트 명칭과 일치하며, 기존 업데이트 사이의 업데이트는 명칭과 같은 영문 대문자 접미사 사용 |
| `FEAT-<번호>` | 업데이트가 바뀌어도 이어지는 같은 기능 |
| `SCR-<번호>` | 기능 내 독립 화면. 상태·모달 이미지는 해당 화면의 보조 자료 |
| `DOC-<번호>` | PRD·IA·기능명세·화면 설명·정책 등 하나의 논리 문서 |
| `<SCR-ID>#<요소 키>` | 화면 설명과 와이어프레임에서 같은 화면요소를 가리키는 참조. Figma 원문의 node ID와 구분 |

원문이 새 Notion 페이지·Figma 버전 페이지로 바뀌어도 같은 기능·화면·문서는 기존 ID 유지. 화면요소 키는 화면을 처음 등록한 원문의 마킹 번호로 고정하고, 이후 원문 번호가 바뀐 화면은 화면 설명의 번호 열에 버전별 원문 번호를 함께 표시. 버전 없이 말한 번호는 최신 원문 번호 기준.

| 표기 형식 | 뜻 | 쓰이는 곳 |
| --- | --- | --- |
| `v.<업데이트>` | 서비스 업데이트. 숫자가 클수록, 같은 숫자에서는 접미사 없음 → A → B 순으로 뒤 | 문서 상단 `도입: v.N`·`전면 개편: v.N`, 항목 앞 업데이트 배지 |
| `v.<업데이트>.<순번>` | 화면설계서 버전 (Figma 화면설계서 페이지 버전). 업데이트 순서 다음 순번 순 | 화면 설명·와이어프레임의 `version`, 화면 설명 번호 열의 원문 버전, 이전 버전 화면 이미지 파일명 |

화면설계서는 와이어프레임이나 화면 설명의 기능·정책이 바뀌면 버전을 올리며, 같은 기능의 와이어프레임과 화면 설명은 같은 버전 사용. 기획이 바뀌지 않는 문구·참조·오탈자 정정은 같은 버전에서 고치고 변경 PR로 확인.

## 특정 업데이트 기준으로 보기

현재 확정 기획은 main 최신본에서 바로 확인. 지난 업데이트 시점의 기획이 필요할 때만 아래 순서로 대조.

1. 기능명세·정책 문서 상단의 `도입: v.N`(전면 개편한 문서는 `전면 개편: v.N`)으로 문서의 기준 업데이트 확인. 표시 없는 항목은 그 업데이트의 내용. 전면 개편 이전 업데이트 기준은 개편 PR의 병합 직전 커밋 파일로 확인하며, 개편 PR의 병합 커밋은 개편 후 내용이므로 사용하지 않음.
2. 항목 앞 업데이트 배지(예: `` `v.N` ``)는 이후 업데이트에서 추가·변경된 항목. 대상 업데이트보다 뒤의 배지 항목은 업데이트 `manifest.json`의 `changes[]`에 연결된 PR에서 대조해 새로 생긴 항목이면 제외, 변경된 항목이면 해당 PR의 변경 전 내용(병합 직전 커밋)으로 확인. 이후 삭제된 항목도 같은 PR의 변경 전 내용에서 확인.
3. 배지 표기가 없는 문서(화면 설명 등)는 업데이트 `manifest.json`의 `features[]`·`changes[]`에 기록된 변경 전후 버전과 PR로 대조.

문서를 추가·수정하거나 PR을 작성할 때는 [AGENTS.md](AGENTS.md)의 편집·관리 기준 적용.
