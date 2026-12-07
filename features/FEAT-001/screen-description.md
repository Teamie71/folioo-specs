---
document_id: DOC-003
document_type: screen-description
feature_id: FEAT-001
update_id: UPD-003
version_policy: legacy
source_version: "v.3.9"
wireframe_version: "v.3.9"
---

# 직무 찾기 화면 설명

- 기능명세: [spec.md](spec.md)
- 와이어프레임: [wireframe.json](wireframe.json) · 화면요소 연결: [elements.json](elements.json)
- 원문: [Figma 화면설계서 v.3 · v.3.9 (26.09.23) · 직무 찾기 Section](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4112) · 원문 수집 정보: [manifest.json](manifest.json)
- 화면 이미지: 화면별 이미지는 각 화면 항목, Section 전체는 [overview.png](assets/wireframes/overview.png). 원문 Frame 밖 번호 마킹 포함

원문 Section의 화면 옆 「화면 설명」 프레임 내용을 화면별로 옮긴 문서. 번호는 원문 마킹 번호, 「컴포넌트 + 액션」과 「시나리오 : 예상 결과」는 원문 문구 그대로 유지.

## 페이지 정보

| 항목 | 내용 |
| --- | --- |
| 페이지명 | 직무 찾기 |
| 페이지 경로 | [랜딩페이지] > ‘테스트 시작하기’ 버튼 클릭 시<br>네비바 ‘직무 찾기’ 탭 클릭 시<br>Footer ‘직무 찾기’ 버튼 클릭 시 |
| 페이지 권한 | 로그인 상태의 사용자: 모든 권한<br>비로그인 상태의 사용자: [직무 찾기 - 결과] 페이지 내 일부 콘텐츠 조회 불가 |

## SCR-001 직무 찾기 - 메인

- Figma: [직무 찾기 - 메인](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4410)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4604)

![SCR-001 직무 찾기 - 메인](assets/wireframes/SCR-001.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 0 | 기능 진입 시 표시할 페이지 | 저장된 테스트 결과가 있는 로그인 상태의 사용자 : [직무 찾기 - 결과]<br>비로그인 또는 저장된 테스트 결과가 없는 로그인 상태의 사용자 : [직무 찾기 - 메인] |
| 1 | ‘테스트 시작하기’ 버튼 | 클릭 시 [직무 찾기 - 전공] 페이지로 이동한다.<br>로그인 사용자의 이전 결과가 있는 경우, 클릭 시점에 이전 결과와 사용자의 연결을 해제한다. |

- 0·1번 규칙: 기능 정책 [결과 저장](policies/result-storage.md)과 같은 기준

## SCR-002 직무 찾기 - 전공

- Figma: [직무 찾기 - 전공](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4113)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4619)

![SCR-002 직무 찾기 - 전공](assets/wireframes/SCR-002.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 1 | 전공 태그 | 클릭 시 해당 태그가 선택 상태로 전환되며,<br>선택된 태그를 다시 클릭하면 해당 태그가 미선택 상태로 전환된다.<br>선택된 태그가 있는 상태로 다른 태그를 클릭하면 기존에 선택된 태그는 미선택 상태로 전환되고, 새로 선택된 태그가 선택 상태로 전환된다.<br>최대 1개의 태그를 선택할 수 있다. |
| 2 | ‘다음 단계로 →’ 버튼 | 클릭 시 [직무 찾기 - 흥미] 페이지로 이동한다.<br><br>선택된 태그가 존재하는 경우 버튼이 활성화되며, 모든 태그가 미선택 상태인 경우 버튼이 비활성화된다. |

## SCR-003 직무 찾기 - 흥미

- Figma: [직무 찾기 - 흥미](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4235)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4650)

![SCR-003 직무 찾기 - 흥미](assets/wireframes/SCR-003.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 1 | 흥미 테스트 문항 | 각 문항이 가지는 6단계의 응답 중 하나씩만 선택 가능하다.<br>해당 문항에 선택된 응답이 있는 상태로 다른 응답을 클릭하면 기존에 선택된 응답은 미선택 상태로 전환되고, 새로 선택된 응답이 선택 상태로 전환된다.<br><br>한 문항에 응답한 직후, 응답이 없는 상태인 문항 중 가장 상단에 위치한 문항으로 자동 스크롤 한다. |
| 2 | ‘다음 단계로 →’ 버튼 | 클릭 시 [직무 찾기 - 가치관] 페이지로 이동한다.<br><br>모든 문항에 대한 응답이 존재하는 경우 버튼이 활성화되며, 하나의 문항이라도 응답이 존재하지 않는 경우 버튼이 비활성화된다. |

## SCR-004 직무 찾기 - 가치관

- Figma: [직무 찾기 - 가치관](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4184)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4635)

![SCR-004 직무 찾기 - 가치관](assets/wireframes/SCR-004.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 1 | 가치관 밸런스게임 카드 | 클릭 시 해당 카드가 선택되며, 다음 문항을 표시한다.<br>마지막 문항의 카드 클릭 시 [직무 찾기 - 대기] 페이지로 이동한다. |
| 2 | ‘이전 문항’ 텍스트 버튼 | 첫 번째 문항에는 표시하지 않고, 두 번째 문항부터 마지막 문항까지 표시한다.<br>클릭 시 이전 문항을 표시하며, 해당 문항의 모든 카드를 미선택 상태로 표시한다. |

## SCR-005 직무 찾기 - 대기

- Figma: [직무 찾기 - 대기](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4213)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4667)

![SCR-005 직무 찾기 - 대기](assets/wireframes/SCR-005.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 0 | 페이지 이탈 | 로그인한 사용자가 [직무 찾기 - 대기] 페이지에서 이탈해도 작업을 계속하고, 저장한다.<br><br>[직무 찾기 - 전공], [직무 찾기 - 흥미], [직무 찾기 - 가치관] 페이지에서 사용자가 이탈하면 로그인 여부와 관계 없이 내용을 저장하지 않는다. |

- 0번 규칙: 기능 정책 [결과 저장](policies/result-storage.md)과 같은 기준

## SCR-006 직무 찾기 - 결과

- Figma: [직무 찾기 - 결과](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4436)
- 원문 설명 위치: [화면 설명](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4844)
- 보조 요소: [전체 유형 모달](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-5004) · [비로그인 직무 카드](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=2138-1138) · [비로그인 기업 형태 카드](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=2138-1139) · [링크 복사 토스트 메세지](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4974)

![SCR-006 직무 찾기 - 결과](assets/wireframes/SCR-006.png)

![전체 유형 모달](assets/wireframes/SCR-006-all-types-modal.png)

![비로그인 직무 카드](assets/wireframes/SCR-006-guest-job-card.png)

![비로그인 기업 형태 카드](assets/wireframes/SCR-006-guest-company-card.png)

![링크 복사 토스트 메세지](assets/wireframes/SCR-006-link-copied-toast.png)

| 번호 | 컴포넌트 + 액션 | 시나리오 : 예상 결과 |
| --- | --- | --- |
| 0 | 결과 텍스트 | 결과에 따라 달리 표시하는 텍스트는 직무 찾기 DB를 따른다. (직무 찾기 DB 바로가기) |
| 1 | 사용자 이름 | 로그인 상태: 계정 이름 표시<br>비로그인 상태: ‘OOO’ 표시 |
| 2 | 제목 영역 | 사용자의 ‘{1순위 근무 조건 텍스트}\n{흥미 유형 1순위 텍스트} 인재’로 구성한다. |
| 3 | 전공 영역 | 사용자가 선택한 전공 태그 내의 텍스트를 표시한다.<br>선택한 태그가 ‘전공과 관계없이 찾기’ 또는 ‘기타’인 경우, ‘전공과 관계없이 찾기’로 표시한다. |
| 4 | 흥미 유형 영역 | 사용자의 흥미 유형 그래프와 상위 흥미 유형 설명을 표시한다.<br>1순위 흥미 유형 점수의 85% 이상인 유형을 최대 3개까지 표시한다. |
| 5 | ‘전체 유형별 특성 보기’ 버튼 | 클릭 시 전체 유형 모달 (5-1)을 표시한다. |
| 5-1 | 전체 유형 모달 |  |
| 6 | 선호 근무 조건 영역 | 사용자의 선호 근무 조건 1~3위를 순위대로 표시한다. |
| 7 | 직무 카드 | 로그인 상태: 전체 내용을 확인할 수 있다.<br>비로그인 상태: 비로그인 직무 카드 (7-1)와 같이 표시한다. 직무명과 아코디언 내의 내용은 Blur 처리하며, 적합도 태그는 표시한다. ’로그인하고 결과 확인하기’ 버튼 클릭 시 [로그인] 페이지로 이동한다.<br><br>아코디언을 통해 전체 내용을 확인할 수 있으며, default는 아코디언이 닫힌 상태로 한다.<br>적합도 태그 내의 변수에는 해당 직무에 대한 사용자의 최종 점수 x100을 표시한다. |
| 7-1 | 비로그인 직무 카드 |  |
| 8 | 기업 형태 카드 | 로그인 상태: 전체 내용을 확인할 수 있다.<br>비로그인 상태: 비로그인 기업 형태 카드 (8-1)와 같이 표시한다. 기업 형태명과 아코디언 내의 내용은 Blur 처리한다. ’로그인하고 결과 확인하기’ 버튼 클릭 시 [로그인] 페이지로 이동한다.<br><br>아코디언을 통해 전체 내용을 확인할 수 있으며, default는 아코디언이 닫힌 상태로 한다. |
| 8-1 | 비로그인 기업 형태 카드 |  |
| 9 | 경험 정리 소개 영상 |  |
| 10 | ‘경험 정리 시작하기’ 버튼 | 로그인 상태로 클릭 시 [경험 정리] 페이지로 이동<br><br>비로그인 상태로 클릭 시 로그인 안내 모달 (공통 5)을 표시하고, [로그인] 페이지로 이동한다. |
| 11 | ‘결과 공유하기’ 버튼 | 로그인 상태로 클릭 시 공유 링크를 생성하고, 클립보드에 링크를 복사하며 링크 복사 토스트 메세지 (11-1)을 표시한다.<br>공유 링크 클릭 시 [직무 찾기 - 결과 공유] 페이지 (11-2)가 표시되며, ‘직무 찾기 테스트 시작하기’ 버튼 (11-3) 이하의 내용은 [직무 찾기- 결과] 페이지와 동일하게 표시한다. 단, 로그인하지 않아도 모든 내용이 표시된다.<br>‘직무 찾기 테스트 시작하기’ 버튼 (11-3) 클릭 시 [직무 찾기 - 전공] 페이지로 이동한다. 이전 결과가 있는 로그인 사용자의 경우, 클릭 시점에 이전 결과와 사용자의 연결을 해제한다.<br><br>비로그인 상태로 클릭 시 로그인 안내 모달 (공통 5)을 표시하고, [로그인] 페이지로 이동한다. |
| 11-1 | 링크 복사 토스트 메세지 |  |
| 11-2 | [직무 찾기 - 결과 공유] 페이지 |  |
| 11-3 | ‘직무 찾기 테스트 시작하기’ 버튼 |  |
| 12 | ‘테스트 다시 하기’ 버튼 | 클릭 시 [직무 찾기 - 메인] 페이지로 이동한다.<br>이전 결과는 [직무 찾기 - 메인] 페이지의 ‘테스트 시작하기’ 버튼 클릭 시점에 사용자와의 연결을 해제한다. |

- 결과 저장·11·12번 규칙: 기능 정책 [결과 저장](policies/result-storage.md)
- 0번의 「직무 찾기 DB」 레포 보관본: [spec.md의 직무 찾기 DB](spec.md#직무-찾기-db)
- 10·11번의 「로그인 안내 모달 (공통 5)」: 같은 Figma 페이지 [공통 Section](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-1133)의 5번 [로그인 안내 모달](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-1552). 레포 문서: [FEAT-012 공통 SCR-032](../FEAT-012/screen-description.md#scr-032-공통) 5번(`SCR-032#5`)

## SCR-007 직무 찾기 - 결과 공유

- Figma: [직무 찾기 - 결과 공유](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-4700)
- 원문 설명 위치: 별도 화면 설명 프레임 없음. [SCR-006](#scr-006-직무-찾기---결과)의 11·11-2·11-3 설명에 포함

![SCR-007 직무 찾기 - 결과 공유](assets/wireframes/SCR-007.png)
