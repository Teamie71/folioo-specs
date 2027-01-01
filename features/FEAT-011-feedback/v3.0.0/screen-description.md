---
document_id: DOC-038
document_type: screen-description
feature_id: FEAT-011
version: "v3.0.0-9"
revision_status: source-synced
---

# 피드백 화면 설명

- 기능명세: [spec.md](spec.md)
- 와이어프레임: [wireframe.json](wireframe.json) · 화면요소 연결: [elements.json](elements.json)
- 원문: [Figma 화면설계서 v.3 · v.3.9 (26.09.23)](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-1132) · [Figma 화면설계서 v.1 · v.1.16 (2026.03.01)](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3132-4255) · [v.1.17](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3308-6437) · 원문 수집 정보: [manifest.json](manifest.json)
- 화면 이미지: 최신 원문(v3.0.0-9) 화면을 화면요소 번호 마킹과 함께 추출. 이전 원문 번호 이미지는 `<SCR-ID>-v<버전>.png`로 보관

v1.0.0-17·v3.0.0-9 화면설계서를 합친 문서. v3.0.0-9는 바뀐 요소에만 설명이 있어 설명이 있는 요소는 v3.0.0-9, 나머지는 이전 원문 설명 유지. v3.0.0-9 화면에서 사라진 요소는 각 화면의 「v3.0.0-9에서 삭제된 요소」에 분리

- 번호 읽기: 버전 없는 번호는 최신 원문(v3.0.0-9) 마킹 번호. 「v1.0.0-16 2」처럼 버전이 붙은 번호는 해당 버전 이미지의 마킹 번호이며 설명도 해당 버전 기준. 현재 화면 모습은 최신(v3.0.0-9) 이미지로 확인
- 요소 키: 레포 고정 ID(`<SCR-ID>#<요소 키>`). 처음 등록한 원문 번호를 유지하며 버전별 번호는 [elements.json](elements.json)의 `labels`
- 공통 참조: 이전 원문 설명의 「(공통 N)」은 [v1.0.0 공통(FEAT-008)](../../FEAT-008-common/v1.0.0/screen-description.md) 번호, v3.0.0-9 설명의 「(공통 N)」은 [v3.0.0 공통(FEAT-012)](../../FEAT-012-common/v3.0.0/screen-description.md) 번호

## SCR-031 피드백

- Figma v3.0.0-9: [Section 피드백](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-5059) · [화면 Frame · folioo 사용 후기](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-5103) · [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-5060)
- Figma v1.0.0-17: [v.1.17 · 피드백 Frame](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3322-51) · [보상 지급 안내 모달](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3423-3205) · [피드백 제출 완료 모달](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3423-3234)

| 항목 | 내용 |
| --- | --- |
| 페이지명 | 피드백 |
| 페이지 경로 | Footer의 '서비스 피드백 남기기' 버튼 클릭 시<br>피드백 요청 배너의 ‘피드백 남기기’ 텍스트 링크 클릭 시<br>피드백 플로팅 버튼 (공통 7) 클릭 시 |
| 페이지 권한 | 로그인 상태의 사용자 |

![SCR-031 피드백 (v3.0.0-9)](assets/wireframes/SCR-031.png)

<details>
<summary>이전 원문 번호 이미지 (v1.0.0-17)</summary>

![SCR-031 피드백 (v1.0.0-17)](assets/wireframes/SCR-031-v1.0.0-17.png)

</details>

| 번호 | 요소 키 | 화면요소 | 설명 |
| --- | --- | --- | --- |
| v1.0.0-17 0 | 0 | 페이지 권한 및 경로 | [페이지 권한]<br>로그인 상태의 사용자<br><br>[페이지 경로]<br>Footer의 '서비스 피드백 남기기' 버튼 클릭 시<br>피드백 요청 배너의 ‘피드백 남기기’ 텍스트 링크 클릭 시<br>피드백 플로팅 버튼 (공통 7) 클릭 시<br>(v3.0.0-9 화면 머리말 기준) |
| 1 | 1 | 뒤로가기 아이콘 | 클릭 시 사용자 히스토리 기준 이전 페이지로 이동한다. |
| 2 | 2 | 답변 수집 | [체크박스]<br>빈 체크박스 또는 선택지 텍스트 영역 클릭 시 해당 체크박스가 채워진다.<br>채워진 체크박스 또는 선택지 텍스트 영역 클릭 시 해당 체크박스가 비워진다.<br>모든 답변은 단일 선택만 가능하며, 이미 하나의 체크박스가 채워진 상태로 다른 체크박스 클릭 시, 기존 체크박스가 해제되고 새로 선택한 체크박스가 채워진다.<br>[기타]<br>‘기타’ 체크박스 또는 응답 row 클릭 시 해당 체크박스가 채워지며, 우측의 입력 필드가 활성화된다.<br>‘기타’ 우측의 입력 필드를 클릭하면, ‘기타’ 체크박스가 채워진다.<br>‘기타’ 우측의 입력 필드는 각 200자씩, 모든 문자 입력이 가능하다. |
| 3 | 3 | 텍스트 에어리어 | 각 500자씩, 모든 문자 입력이 가능하다. |
| 4 | 4 | ‘제출하기’ 버튼 | 하나의 문항이라도 선택/입력값이 존재하는 경우 버튼이 활성화되며,<br>모든 문항에 선택/입력값이 존재하지 않는 경우 버튼은 비활성화된다. |
| 4-1 | 4-2 | 피드백 제출 완료 모달 | 사용자가 모달을 닫으면 [피드백] 페이지 진입 이전 페이지로 이동한다. |

### v3.0.0-9에서 삭제된 요소

| 이전 번호 | 요소 키 | 화면요소 |
| --- | --- | --- |
| v1.0.0-17 4-1 | 4-1 | 보상 지급 안내 모달 |
| v1.0.0-17 4-3 | 4-3 | 미선택 오류메세지 |

- v1.0.0-17 신규 화면. 0번(페이지 권한 및 경로)은 화면 마킹 없는 설명
