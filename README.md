# Folioo 기획 문서

**업데이트별 전체 계획과 기능별 상세 명세를 나누어 관리하는 레포.**

원문 작성은 Notion·Figma·Markdown, 문서별 최신 승인본과 변경 이력은 GitHub에서 관리. 각 문서는 main에 반영된 최신본을 현재 확정 기획으로 사용하고 이후 변경도 PR로 계속 갱신.

## 기획 문서 읽는 순서

1. [업데이트 색인](registry/updates.json)에서 대상 업데이트를 찾고 PRD의 목적·범위와 IA의 기능·화면 구조 확인.
2. [기능 색인](registry/features.json)에서 해당 기능의 `spec.md`로 이동. 명세 상단에 연결된 상위 기획·공통 정책과 상세 요구사항 확인.
3. 화면 동작은 `screen-description.md`, 선택 와이어프레임과 화면 이미지는 `wireframe.json`·`assets/wireframes/`에서 함께 확인. 요소 참조는 `elements.json`, 기능 전용 정책은 해당 기능의 `policies/` 참조.
4. 업데이트 내 기능 변경은 업데이트 `manifest.json`의 `features[]`와 각 기능의 `changes[]`·연결 PR에서 확인. 이전 내용은 해당 문서의 변경 PR과 실제 병합 커밋에서 조회.
5. 특정 업데이트 기준으로 볼 때는 업데이트를 명시. 기능명세·정책 문서의 `도입: v.N`(전면 개편한 문서는 `전면 개편: v.N` 기준)과 항목 앞 업데이트 배지(예: `` `v.3` ``)로 각 정책이 속한 업데이트 확인. 이후 업데이트 배지 항목은 해당 `changes[]`의 PR에서 새로 생긴 항목이면 제외하고 변경된 항목이면 당시 내용으로 확인. 이후 삭제된 항목도 같은 PR에서 확인. 배지 표기가 없는 문서는 4번의 `features[]`·`changes[]`로 대조.

## 문서 기준

| 구분 | 조회 기준 |
| --- | --- |
| 현재 확정 기획 | 각 문서의 `main` 최신본. 변경 PR이 병합되면 해당 문서의 기준도 갱신 |
| 검토 중인 변경 | 해당 PR의 문서와 변경 내용. 승인본과 구분 |
| 이전 내용 | 문서별 변경 PR의 실제 병합 커밋에서 당시 파일 조회. 현재 파일을 과거 내용으로 간주하지 않음 |

PRD는 목적·범위, IA는 구조, 공통 정책은 적용 원칙의 기준. 기능명세는 이를 구체화하고 화면 설명·와이어프레임은 같은 기능명세에 연결. 기능별 예외는 명시·승인된 범위에 적용. 같은 조건의 문서가 충돌하면 적용 범위와 버전을 확인한 뒤 기획 담당자에게 확인.

## 관리 구조

업데이트별 PRD·IA는 별도로 보관하고 같은 기능의 상세 문서는 고정된 기능 폴더에서 계속 갱신. 업데이트 manifest는 각 변경이 어느 업데이트·기능·문서에 해당하는지 연결하고, 현재 내용은 각 문서의 최신 승인본에서 조회.

| 관리 단위 | 경로 | 담는 내용 |
| --- | --- | --- |
| 업데이트별 계획 | `updates/<UPD-ID>/` | PRD·IA, 적용 기능·계승 출처·개별 변경과 PR 연결 |
| 기능별 상세 | `features/<FEAT-ID>/` | 기능명세·화면 설명·Figma 와이어프레임 연결·기능 전용 정책 |
| 공통 정책 | `policies/` | 여러 기능에 공통으로 적용되는 정책 |
| 결정 근거 | `decisions/<FEAT-ID>.md` | 기능 ID 하나당 문서 하나에 해당 기능의 결정 내용과 근거 누적. 업데이트 문서와는 연결하지 않음 |
| 문서 색인 | `registry/` | 업데이트·기능·화면·문서 ID와 실제 파일 위치 |

```mermaid
flowchart TD
    U["업데이트별 PRD·IA"] -->|기획 기준| F["기능별 명세"]
    P["공통 정책"] -->|적용 원칙| F
    M["업데이트 manifest"] -->|기능·계승·변경 연결| F
    F --> S["화면 설명·와이어프레임"]
    M -->|문서별 변경 연결| H["변경 PR·병합 커밋"]
    H -->|당시 내용 조회| D["문서의 이전 버전"]
```

## ID와 버전 읽기

| ID | 식별 대상 |
| --- | --- |
| `UPD-<번호>` | 하나의 서비스 업데이트와 해당 계획. 번호는 업데이트 명칭과 일치. 기존 업데이트 사이의 업데이트는 명칭과 같은 영문 대문자 접미사 사용 (v.3A → `UPD-003A`) |
| `FEAT-<번호>` | 업데이트가 바뀌어도 이어지는 같은 기능 |
| `SCR-<번호>` | 기능 내 독립 화면. 상태·모달 이미지는 해당 화면의 보조 자료 |
| `DOC-<번호>` | PRD·IA·기능명세·화면 설명·정책 등 하나의 논리 문서 |

후속 Notion 페이지·Figma 버전 페이지로 바뀌어도 같은 기능·문서는 기존 ID로 연결. 화면요소 참조 ID(`<SCR-ID>#<요소 키>`)는 와이어프레임과 설명의 대응 표시이며 Figma의 원문 node ID와 구분. 요소 키는 처음 등록한 원문의 마킹 번호로 고정하고, 이후 원문 번호가 바뀐 화면은 화면 설명의 번호 열에 버전별 원문 번호를 함께 표시. 버전 없이 말한 번호는 최신 원문 번호 기준.

서비스 업데이트 번호와 개별 문서 버전은 별개. v.3까지 레거시 문서는 원문 표기 유지. v.3A부터 새 체계는 와이어프레임 `vM.m`, 화면 설명 `vM.m.p`를 사용하며 모든 자리는 1 이상의 정수.

| 표기 예 | 뜻 | 쓰이는 곳 |
| --- | --- | --- |
| `v.1`·`v.3`·`v.3A` | 서비스 업데이트 (`UPD-001`·`UPD-003`·`UPD-003A`) | `도입: v.N`·`전면 개편: v.N`, 항목 앞 업데이트 배지 |
| `v.1.16`·`v.3.9` | 레거시 Figma 화면설계서 원문 버전 (v.3까지) | 화면 설명 번호 열의 원문 버전 표기, `<SCR-ID>-v<원문 버전>.png` |
| `v1.1`·`v1.1.1` | 새 체계 관리 버전 (v.3A부터, 와이어프레임·화면 설명) | 문서 front matter·manifest의 `version` |

| 변경 | 와이어프레임 | 화면 설명 |
| --- | --- | --- |
| 새 체계 최초 작성·이관 | `v1.1` | `v1.1.1` |
| 설명만 수정 | `v1.1` 유지 | `v1.1.2` |
| 와이어프레임 변경 | `v1.2` | `v1.2.1` |
| 큰 버전 변경 | `v2.1` | `v2.1.1` |

새 체계 이관 시 원래 버전은 출처로 보존. 이후 서비스 업데이트가 바뀌어도 관리 버전은 이어서 증가. 현재 원문·선택 버전·상위 기획 연결은 기능 `manifest.json`, 업데이트 적용·계승·개별 변경은 업데이트 `manifest.json`에서 확인.

## 폴더와 파일

```text
folioo-specs/
├── updates/                            # 업데이트별 전체 계획
│   └── <UPD-ID>/
│       ├── PRD.md                      # 업데이트 전체 기획
│       ├── IA.md                       # IA 구조와 Figma 연결
│       ├── manifest.json               # 원문·기능 적용·변경 이력
│       └── assets/
│           ├── ia.png                  # IA 전체 이미지
│           └── prd/
│               └── <image-name>.png    # PRD 본문 첨부 이미지
├── features/                           # 기능별 상세 문서
│   └── <FEAT-ID>/
│       ├── spec.md                     # 기능 개요·관련 문서·기능명세
│       ├── screen-description.md       # 화면 설명·정책·예외
│       ├── wireframe.json              # Figma 위치와 선택 버전
│       ├── elements.json               # 화면요소 ID 연결
│       ├── manifest.json               # 원문·선택 버전·상위 기획 연결
│       ├── policies/
│       │   └── <policy-name>.md        # 기능 전용 정책
│       └── assets/                     # 첨부자료
│           ├── data/                   # 참고 데이터
│           │   └── <data-name>.csv
│           └── wireframes/             # 화면·보조 상태·Section PNG
│               ├── <SCR-ID>.png
│               ├── <SCR-ID>-<state-name>.png
│               ├── overview.png
│               └── <section-name>/
│                   └── overview.png  # 여러 Section을 사용하는 기능의 전체 이미지
├── policies/                           # 공통 정책
│   └── <policy-name>.md
├── decisions/                          # 기능별 결정 내용과 근거
│   └── <FEAT-ID>.md
├── registry/                           # ID와 파일 위치 색인
│   ├── updates.json                    # 업데이트와 문서 위치
│   ├── documents.json                  # 문서 ID와 위치
│   ├── features.json                   # 기능 ID와 위치
│   └── screens.json                    # 화면 ID와 위치
├── scripts/
│   └── check_specs.py                  # 기획 정합성 검사 (읽기 전용)
├── .github/
│   └── workflows/
│       └── check-specs.yml             # PR·main 정합성 검사 실행
├── README.md                           # 레포 소개와 문서 탐색
├── AGENTS.md                           # 문서 편집·관리·커밋·PR 기준
├── .coderabbit.yaml                    # CodeRabbit 설정
└── .gitignore                          # 로컬 파일 제외 규칙
```

문서 찾기: [업데이트 색인](registry/updates.json) · [기능 색인](registry/features.json) · [화면 색인](registry/screens.json) · [문서 색인](registry/documents.json)

## 다음 업데이트와 과거 문서

- 새 업데이트: `updates/<새 UPD-ID>/`에 독립 PRD·IA 보관. 이전 업데이트의 계획 문서도 같은 위치에 보존.
- 같은 기능의 유지·수정: `features/<같은 FEAT-ID>/`의 문서를 계속 갱신. 변경하지 않은 기능·정책은 기존 최신본 계승. 업데이트 manifest에서 개별 변경의 대상 문서·변경 전후 버전·PR 연결 확인.
- 이전 내용 조회: 문서 ID·경로로 해당 변경 PR을 찾고 실제 병합 커밋의 파일 조회. 같은 업데이트 안에서 여러 번 바뀐 문서도 변경 건별로 확인.
- 화면 설명 정리: 부분 변경이 쌓여 한 화면에 여러 원문 버전 행이 섞이면, 해당 업데이트에서 화면 설명 전체를 새 원문으로 작성해 정리 가능. 이전 버전 행·이미지는 본문에서 빠지고 변경 PR로 조회.

문서를 추가·수정하거나 PR을 작성할 때는 [AGENTS.md](AGENTS.md)의 편집·관리 기준 적용.

<details>
<summary>문서 유형별 상세 파일 배치</summary>

### 업데이트 폴더: updates/&lt;UPD-ID&gt;/

| 파일 | 내용 |
| --- | --- |
| `PRD.md` | 업데이트 전체 기획 |
| `IA.md` | IA 텍스트 구조와 Figma 원문 연결 |
| `manifest.json` | 원문·수집 정보와 적용 기능·계승 출처·개별 변경·관련 PR |
| `assets/ia.png` | Figma IA 전체 이미지 |
| `assets/prd/` | PRD 본문에 첨부한 이미지 |

### 기능 폴더: features/&lt;FEAT-ID&gt;/

| 파일 | 내용 |
| --- | --- |
| `spec.md` | 상단의 기능 개요·상위 기획·관련 문서 링크와 상세 요구사항 |
| `screen-description.md` | 화면 설명·정책·예외와 화면요소 ID 참조 |
| `wireframe.json` | 선택한 Figma 파일·페이지·기능 Section·화면 Frame·버전과 이미지 경로 |
| `elements.json` | 화면 설명에서 참조하는 요소 ID와 Figma 요소 연결 |
| `manifest.json` | 원문·원문 내용 해시·선택 버전·관련 파일과 상위 PRD·IA·공통 정책 연결 |
| `policies/<policy-name>.md` | 기능 전용 정책 |
| `assets/data/` | 스프레드시트·CSV 등 참고 데이터 |
| `assets/wireframes/` | 화면·보조 상태·Section의 PNG |

### 공통 문서

| 경로 | 내용 |
| --- | --- |
| `policies/<policy-name>.md` | 여러 기능이 함께 참조하는 공통 정책 |
| `decisions/<FEAT-ID>.md` | 해당 기능의 결정별 내용·이유·근거 자료·적용 대상·대안·결정일·대체 관계 |

</details>
