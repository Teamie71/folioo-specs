---
document_id: DOC-043
document_type: screen-description
feature_id: FEAT-003
update_id: UPD-003A
version: "v.3A.1"
revision_status: source-synced
---

# 경험정리 에이전트 화면 설명

- 기능명세: [spec.md](spec.md)
- 와이어프레임: [wireframe.json](wireframe.json) · 화면요소 연결: [elements.json](elements.json)
- 원문: [Figma 화면설계서 v.3A · v.3A.1](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=0-1) · 원문 수집 정보: [manifest.json](manifest.json)
- 화면 이미지: Section 렌더에서 화면 영역을 화면요소 번호 마킹과 함께 추출

Figma 화면설계서 v.3A.1 「에이전트」 Section의 화면 설명. v.3A 전면 개편에 따라 화면 설명 전체를 v.3A.1 원문 기준으로 작성. 화면요소명과 설명은 원문 문구 유지. 에이전트 탭은 [경험 정리](../FEAT-002/screen-description.md) 화면 안에 표시

- 번호 읽기: 「번호」는 v.3A.1 원문 마킹 번호, 설명 속 번호 참조도 v.3A.1 번호
- 요소 키: 레포 고정 ID(`<SCR-ID>#<요소 키>`). v.3.9에서 처음 등록한 요소는 v.3.9 번호를 유지하고, v.3A.1 새 요소는 쓰지 않은 번호를 부여. 버전별 번호는 [elements.json](elements.json)의 `labels`
- 공통 참조: 「(공통 N)」은 [공통(FEAT-012)](../FEAT-012/screen-description.md) SCR-032의 N번 요소
- v.3.9 「카카오톡 연동」(SCR-034) 요소는 v.3A.1에서 에이전트 Section으로 이동하여 SCR-033 요소로 등록

## SCR-033 에이전트

- Figma: [Section 에이전트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-245) · [화면 설명](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=80-521)
- 화면 Frame: [에이전트 채팅 - 시작 전](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=36-745) · [에이전트 리스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=36-788) · [에이전트 채팅 - 진행 중](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=39-815) · [에이전트 채팅 - 조회 실패](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-115) · [에이전트 응답 (반영 완료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=39-838) · [에이전트 응답 (되돌리기 완료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-429) · [에이전트 응답 (대기 중)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-368) · [사용자 입력 (hover 시)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-425) · [사용자 입력 (카카오톡으로 전송 시)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=90-376) · [사용자 입력 (파일 첨부)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-439) · [에이전트 응답 (질문 이후)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-821) · [에이전트 응답 (파일 처리 실패)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=73-597) · [에이전트 응답 (질문 이후, 사용자 선택)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-831) · [에이전트 응답 (질문 이후, 시간 만료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-855) · [에이전트 응답 (실패)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=41-295) · [에이전트 응답 (대기 중 질문)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=46-291) · [에이전트 리스트 - 조회 실패](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-166) · [에이전트 응답 (중지)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=141-101)

![SCR-033 에이전트 채팅 - 시작 전](assets/wireframes/SCR-033.png)

- 다른 화면·상태 이미지: [보조 화면·상태](#보조-화면상태) · Section 전체: [Section 전체 이미지](#section-전체-이미지)

| 번호 | 요소 키 | 화면요소 | 설명 |
| --- | --- | --- | --- |
| 번호 없음 | - | 탭 권한 | 비로그인 상태의 사용자<br>채팅 입력 필드 (11) 내 입력 및 파일 첨부 가능<br>채팅 전송 버튼 (13)의 활성화 조건은 로그인 상태와 동일하며, 클릭 시 로그인 안내 모달 (공통 5)을 표시하고 전송하지 않음 (13-1)<br>비로그인 상태에서도 사용자가 새로운 2단계 블록 (활동)을 생성하면, 해당 에이전트가 에이전트 리스트 (3)에 표시되고, 에이전트 채팅 (6)에 진입 가능<br>로그인 상태의 사용자: 모든 권한 보유 |
| 1 | 1-4 | 에이전트 탭 아이콘 | 클릭 시<br>탭이 열린 상태: 에이전트 탭이 닫힘<br>탭이 닫힌 상태: 에이전트 탭이 열림<br>default는 에이전트 탭이 열린 상태<br>hover 시<br>탭이 열린 상태: 안내 툴팁 (공통 6) 텍스트 표시: {클릭하여 에이전트 탭 닫기}<br>탭이 닫힌 상태: 안내 툴팁 (공통 6) 텍스트 표시: {클릭하여 에이전트 탭 열기} |
| 2 | 17 | 카카오톡 아이콘 | 클릭 시<br>로그인 상태의 사용자: 카톡 이동 모달 (2-1)을 표시<br>비로그인 상태의 사용자: 로그인 안내 모달 (공통 5)을 표시하고, [로그인] 페이지로 이동<br>hover 시<br>안내 툴팁 (공통 6) 텍스트 표시: {카카오톡으로 이용하기} |
| 2-1 | 17-1 | 카톡 이동 모달 | ‘카카오톡에서 정리하기’ 버튼 클릭 시<br>카카오로 회원가입하거나, 이미 카카오 계정을 연결한 사용자 : Folioo 카카오 채널의 1:1 채팅방으로 이동<br>네이버로 회원가입하고, 카카오 계정을 연결하지 않은 사용자가 클릭 : 카카오 로그인 팝업이 열리고, 사용자가 로그인을 완료하면 Folioo 카카오 채널의 1:1 채팅방으로 이동<br>‘나중에 하기’ 텍스트 링크 클릭 시<br>모달 닫음 |
| 3 | 1 | 에이전트 리스트 | 표시 케이스<br>맵 뷰: 1단계 블록에 포커스한 경우<br>맵 뷰: 포커스한 블록이 없는 경우<br>리스트 뷰: 하위에 2단계 블록이 없는 1단계 블록을 선택한 경우 |
| 3-1 | 3-1 | 에이전트 리스트 - 조회 실패 | 조회 실패 시 표시<br>‘다시 시도’ 클릭 시 조회 재시도 |
| 4 | 18 | 그룹 아코디언 | 각 그룹에 해당하는 활동 에이전트를 아코디언 내에 표시<br>default는 모든 그룹 아코디언이 열린 상태 |
| 5 | 19 | 에이전트 리스트 아이템 | 클릭 시<br>해당 에이전트의 대화 내역이 존재하지 않는 경우 : 에이전트 채팅 - 시작 전 (6)으로 진입<br>해당 에이전트의 대화 내역이 존재하는 경우 : 에이전트 채팅 - 진행 중 (6-1)으로 진입<br>진입 시<br>맵 뷰: 해당 활동으로 자동 스크롤<br>리스트 뷰: 해당 활동 표시<br>작업 진행 상황 표시<br>각 에이전트의 가장 최신 작업 기준으로 작업 진행 상황을 아래와 같이 표시<br>성공 (5-1)<br>사용자가 해당 에이전트 채팅 진입을 통해 확인할 때까지 표시<br>실패 (5-2)<br>사용자가 해당 에이전트 채팅 진입을 통해 확인할 때까지 표시<br>진행 중 (5-3)<br>작업 종료 시까지 계속 표시 |
| 5-1 | 1-2 | 성공 |  |
| 5-2 | 1-3 | 실패 |  |
| 5-3 | 1-1 | 진행 중 |  |
| 6 | 2 | 에이전트 채팅 - 시작 전 | 해당 에이전트의 대화 내역이 존재하지 않는 경우 표시 |
| 6-1 | 2-6 | 에이전트 채팅 - 진행 중 | 해당 에이전트의 대화 내역이 존재하는 경우 표시 |
| 6-2 | 2-7 | 에이전트 채팅 - 조회 실패 | 조회 실패 시 표시<br>‘다시 시도’ 클릭 시 조회 재시도 |
| 7 | 2-5 | 입력 시나리오 | 채팅 시나리오 (7-1)와 파일 시나리오 (7-2) 공통 : 채팅 입력 필드 (11)에 이미 입력값이 존재하는 경우에는 해당 시나리오의 텍스트로 대체 |
| 7-1 | 2-5-1 | 채팅 시나리오 | 클릭 시<br>해당 텍스트가 채팅 입력 필드 (11)에 들어감 |
| 7-2 | 2-5-2 | 파일 시나리오 | 클릭 시<br>해당 텍스트가 채팅 입력 필드 (11)에 들어가고, 파일 탐색기가 열림 |
| 8 | 8 | 사용자 입력 | hover 시 (8-1)<br>하단에 복사 아이콘 표시, 복사 아이콘 클릭 시 해당 입력을 클립보드에 복사<br>모든 사용자 입력에 적용<br>파일 첨부 시 (8-2)<br>상단에 첨부한 파일 카드 (9) 모두 표시<br>카카오톡으로 전송 시 (8-3)<br>하단에 “카카오톡에서 전송” 표시 |
| 8-1 | 8-1 | 사용자 입력 (hover 시) |  |
| 8-2 | 2-3-2 | 사용자 입력 (파일 첨부) |  |
| 8-3 | 8-3 | 사용자 입력 (카카오톡으로 전송 시) |  |
| 9 | 9 | 파일 카드 | 표시 정보<br>파일 이름 및 확장자<br>파일 크기<br>1KB 미만: “1KB”로 표시<br>1KB 이상: 정수 단위의 KB로 표시 (소수점 첫째 자리에서 반올림)<br>1MB 이상: 소수점 첫째 자리까지의 MB로 표시 (소수점 둘째 자리에서 반올림)<br>파일 확장자에 따른 아이콘 |
| 9-1 | 9-1 | 파일 카드 - 처리 실패 | ‘다시 시도’ 버튼 클릭 시, 해당 파일이 채팅 입력 필드 (11)에 들어감<br>채팅 입력 필드 (11)에 이미 5개의 파일이 있는 경우, 파일이 들어가지 않고 개수 초과 토스트 메세지 (12-2) 표시 |
| 9-2 | 9-2 | 파일 카드 - 업로드 중 | 삭제 아이콘 클릭 시, 업로드가 중지되고 해당 파일 삭제 |
| 9-3 | 9-3 | 파일 카드 - 전송 전 | 삭제 아이콘 클릭 시, 해당 파일 삭제 |
| 10 | 10 | 에이전트 응답 | 반영 완료 시 (10-1)<br>‘이전으로 되돌리기’ 버튼 클릭 시 저장된 직전 스냅샷으로 복원 요청<br>되돌리기 진행 중: ‘이전으로 되돌리기’ 버튼 (대기) (10-1-1) 표시<br>되돌리기 완료 후: 에이전트 응답 (되돌리기 완료) (10-1-2) 표시<br>되돌리기 실패 시: 요청 처리 실패 토스트 메세지 (공통 10) 표시: “되돌리기”, ‘이전으로 되돌리기’ 버튼은 클릭 전 상태로 복귀<br>되돌리기 불가 상태: 미표시<br>사용자가 해당 활동을 직접 편집한 경우 (편집 대상은 편집 제한 토스트 (16)와 동일)<br>사용자가 해당 활동의 에이전트에 새로운 채팅을 전송한 경우. 단, 되돌리기 버튼 안내만 수행하는 대화 요청은 제외<br>반영 후 24시간이 지난 경우<br>파일 처리 실패 시 (10-2)<br>일부 또는 전체 파일 처리 실패 시, 처리에 실패한 파일 카드를 파일 카드 - 처리 실패 (9-1)로 표시<br>실패 시 (10-3)<br>AI 처리 실패, 타임아웃, 서버 오류로 자동 재시도 후에도 실패한 경우와 저장 결과를 끝내 확인하지 못한 경우 표시<br>‘다시 시도하기’ 버튼 클릭 시 에이전트 응답 (대기 중) (10-4)으로 전환<br>반영 이력을 먼저 확인하여 이미 반영된 작업은 다시 실행하지 않고 반영 완료 시 (10-1)로 표시<br>대기 중 (10-4)<br>실제 처리 단계에 따른 스트리밍 문구 표시<br>대기 중 질문 시 (10-5)<br>에이전트가 사용자에게 질문을 제공하는 경우 최대 5분간 표시<br>라디오 버튼 및 한 줄 요약 영역<br>선택되지 않은 상태: 해당 옵션 선택<br>선택된 상태: 해당 옵션 취소<br>‘완료’ 버튼 (10-5-1)<br>1개 이상의 옵션을 선택한 경우에만 활성화<br>클릭 시 에이전트에 선택 내용을 전달하며, ‘완료’ 버튼 대기 중 (10-5-2)으로 전환<br>에이전트에 전달 성공 시<br>에이전트 응답 (대기 중) (10-4)으로 전환<br>에이전트에 전달 실패 시<br>요청 처리 실패 토스트 메세지 (공통 10) 표시: “전송”, 선택한 옵션을 유지하고 ‘완료’ 버튼 (10-5-1)으로 복귀<br>선택 취소<br>전송 버튼 - 중지 (13-2)로 작업 중지<br>대기 시간 만료 시 (‘완료’ 버튼 대기 중 (10-5-2) 포함)<br>에이전트 응답 (대기 중) (10-4)으로 전환<br>만료 후 에이전트에 전달 실패가 확인된 경우: 요청 처리 실패 토스트 메세지 (공통 10) 표시: “전송”, 에이전트 응답 (대기 중) (10-4) 유지<br>전달 결과가 도착했을 때 작업이 이미 중지·완료·실패로 끝난 경우<br>전달 실패여도 토스트를 표시하지 않고 중지 시 (10-7), 반영 완료 시 (10-1) 또는 실패 시 (10-3) 상태 유지<br>질문이 포함된 턴의 응답 (10-6)<br>사용자가 질문에 대한 답을 선택한 경우 (10-6-1)<br>모든 옵션을 선택한 경우: 선택 영역 표시, 미선택 영역을 표시하지 않음<br>일부 옵션을 선택한 경우: 선택 영역과 미선택 영역을 구분하여 표시<br>질문 대기 시간이 만료되어 사용자가 답을 선택하지 않은 경우 (10-6-2)<br>미선택 영역을 표시하지 않음<br>“대기 시간이 만료되어 파일 내의 모든 경험이 선택되었어요.” 문구 표시<br>중지 시 (10-7)<br>중지 요청이 접수되면 실제 종료를 기다리지 않고 에이전트 응답 대신 표시<br>‘이전으로 되돌리기’ 버튼 미표시<br>중지 접수 전에 저장이 끝난 경우: 반영 완료 시 (10-1)로 표시 |
| 10-1 | 4 | 에이전트 응답 (반영 완료 시) |  |
| 10-1-1 | 10-1-1 | ‘이전으로 되돌리기’ 버튼 (대기) |  |
| 10-1-2 | 4-1 | 에이전트 응답 (되돌리기 완료) |  |
| 10-2 | 10-2 | 에이전트 응답 (파일 처리 실패) |  |
| 10-3 | 5 | 에이전트 응답 (실패) |  |
| 10-4 | 3 | 에이전트 응답 (대기 중) |  |
| 10-5 | 10-5 | 에이전트 응답 (대기 중 질문) |  |
| 10-5-1 | 10-5-1 | ‘완료’ 버튼 |  |
| 10-5-2 | 10-5-2 | ‘완료’ 버튼 대기 중 |  |
| 10-6 | 10-6 | 에이전트 응답 (질문 이후) |  |
| 10-6-1 | 10-6-1 | 사용자가 질문에 대한 답을 선택한 경우 |  |
| 10-6-2 | 10-6-2 | 질문 대기 시간이 만료되어 사용자가 답을 선택하지 않은 경우 |  |
| 10-7 | 10-7 | 에이전트 응답 (중지) |  |
| 11 | 2-2 | 채팅 입력 필드 | 입력<br>모든 문자 입력이 가능<br>글자수 제한 없음<br>입력 중 자동 줄바꿈 및 세로 확장 기능 적용<br>전송<br>엔터 또는 채팅 전송 버튼 (13)클릭 시 전송<br>전송 시 해당 활동을 read-only로 전환, 에이전트 응답 완료 시 해제 |
| 12 | 2-3 | 파일 업로드 아이콘 | 클릭 시<br>파일 탐색기 열림<br>업로드 진행 중<br>채팅 입력 필드 (11) 내에 파일 카드 - 업로드 중 (9-2) 표시<br>업로드 완료 시<br>채팅 입력 필드 (11) 내에 파일 카드 - 전송 전 (9-3) 표시<br>업로드 실패 시<br>요청 처리 실패 토스트 메세지 (공통 10) 표시: “업로드”<br>파일 제한<br>형식<br>PDF, PNG, JPG/JPEG, DOCX, PPTX, TXT, MD 첨부 가능<br>미지원 형식 첨부 시도 시 해당 파일이 첨부되지 않고, 형식 미준수 토스트 메세지 (12-1) 표시<br>개수<br>턴 당 최대 5개 첨부 가능<br>턴 당 최대 개수를 초과하여 첨부 시도 시 최대 개수까지만 첨부되고, 개수 초과 토스트 메세지 (12-2) 표시<br>크기<br>건당 최대 100MB까지 첨부 가능<br>최대 크기를 초과한 파일 첨부 시도 시 해당 파일이 첨부되지 않고, 크기 초과 토스트 메세지 (12-3) 표시 |
| 12-1 | 2-3-3 | 형식 미준수 토스트 메세지 |  |
| 12-2 | 12-2 | 개수 초과 토스트 메세지 |  |
| 12-3 | 12-3 | 크기 초과 토스트 메세지 |  |
| 13 | 2-4 | 채팅 전송 버튼 | 활성화 조건<br>입력값 또는 첨부파일이 있고 해당 활동의 작업이 진행 중이지 않은 경우 전송 버튼 - 활성화 (13-1) 표시<br>입력값과 첨부파일이 모두 없는 경우 비활성화<br>업로드 중인 파일 카드 (9-2)가 있는 경우 비활성화<br>비로그인 상태에서도 같은 활성화 조건 적용<br>작업 진행 중<br>해당 활동의 에이전트 작업 중에는 전송 버튼 - 중지 (13-2) 표시 |
| 13-1 | 13-1 | 전송 버튼 - 활성화 | 클릭 시<br>로그인 상태의 사용자<br>입력한 텍스트와 첨부파일을 전송하고 사용자 입력 (8)을 대화 내역에 표시<br>에이전트 응답 - 대기 중 (10-4) 표시<br>비로그인 상태의 사용자<br>로그인 안내 모달 (공통 5)을 표시하고, [로그인] 페이지로 이동<br>로그인 후 해당 에이전트 채팅으로 돌아오면 로그인 전 입력한 텍스트와 첨부파일 유지<br>전송 실패 시 요청 처리 실패 토스트 메세지 (공통 10) 표시: “전송” |
| 13-2 | 2-4-1 | 전송 버튼 - 중지 | 클릭 시<br>현재 활동에서 진행 중인 작업에 중지 요청 전송<br>경험 선택 대기 중 (10-5)에도 중지 가능하며, 해당 선택 요청은 종료<br>중지 접수 시<br>에이전트 응답 (중지) (10-7) 표시<br>채팅 전송 버튼 (13)으로 전환되어 새 요청 전송 가능하며, 해당 활동의 편집 제한 해제<br>중지 실패 시<br>요청 처리 실패 토스트 메세지 (공통 10) 표시: “중지”, 작업은 계속 진행 |
| 14 | 7 | 작업 완료 토스트 | [경험 정리] 페이지 내에서 에이전트가 작업에 성공한 경우 표시<br>작업에 실패한 경우에는 작업 실패 토스트 (14-1) 표시<br>미표시<br>작업이 끝난 에이전트의 채팅을 표시하고 있는 경우<br>‘확인하기’ 텍스트 링크 클릭 시<br>해당 활동의 에이전트 채팅으로 진입<br>진입 동작은 에이전트 리스트 아이템 (5) 기준 적용 |
| 14-1 | 14-1 | 작업 실패 토스트 | [경험 정리] 페이지 내에서 에이전트가 작업에 실패한 경우 표시<br>미표시 조건과 ‘확인하기’ 텍스트 링크 클릭 시 동작은 작업 완료 토스트 (14)와 동일 |
| 15 | 15 | 경험 선택 대기 토스트 | [경험 정리] 페이지 내에서 에이전트가 경험 선택을 요청한 경우 (10-5) 표시<br>미표시<br>경험 선택을 요청한 에이전트의 채팅을 표시하고 있는 경우<br>‘확인하기’ 텍스트 링크 클릭 시<br>에이전트 탭이 닫혀 있으면 에이전트 탭을 열고, 해당 활동의 에이전트 채팅으로 진입<br>진입 동작은 에이전트 리스트 아이템 (5) 기준 적용 |
| 16 | 16 | 편집 제한 토스트 | 해당 활동의 에이전트 작업이 진행 중일 때 (경험 선택 대기 포함) 사용자가 해당 활동의 편집을 시도하는 경우 표시<br>편집 대상: 활동명, 3~5단계 블록의 생성/수정/삭제/이동, 실행 취소·다시 실행, 활동 삭제, 그룹 이동, 활동이 속한 그룹 삭제<br>편집은 반영되지 않음 |

- 10-4 실제 처리 단계에 따른 스트리밍 문구: [기능명세 5.7](spec.md#57-스트리밍-문구와-상태-표시)

### v.3A.1에서 삭제된 요소

| 이전 번호 | 요소 키 | 화면요소 |
| --- | --- | --- |
| v.3.9 2-1 | 2-1 | 에이전트 이름 |
| v.3.9 2-2-1 | 2-2-1 | 글자수 초과 토스트 메세지 |
| v.3.9 2-3-1 | 2-3-1 | 파일이 포함된 채팅 입력 필드 |
| v.3.9 2-3-4 | 2-3-4 | 용량 초과 토스트 메세지 |
| v.3.9 2-4-2 | 2-4-2 | 병렬 작업 제한 토스트 메세지 |
| v.3.9 6 | 6 | 일일 채팅 한도 표시 |
| v.3.9 6-1 | 6-1 | 채팅 한도 표시 (10회) |
| v.3.9 6-2 | 6-2 | 채팅 한도 표시 (7회 이후) |
| v.3.9 6-3 | 6-3 | 한도 초과 토스트 메세지 |

## SCR-034 카카오톡 연동

- v.3A.1에서 화면 폐기. 「카카오톡 연동」 Section 없이 카카오톡 아이콘·카톡 이동 모달·카톡 채팅 표시를 [SCR-033 에이전트](#scr-033-에이전트)의 2·2-1·8-3(요소 키 17·17-1·8-3)으로 표시
- v.3.9 원문: [Section 카카오톡 연동](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-6566)

### v.3A.1에서 삭제된 요소

| 이전 번호 | 요소 키 | 화면요소 | 대체 요소 |
| --- | --- | --- | --- |
| v.3.9 1 | 1 | ‘카카오톡으로 이용하기’ 버튼 | SCR-033#17 |
| v.3.9 1-1 | 1-1 | 카톡 이동 모달 | SCR-033#17-1 |
| v.3.9 2 | 2 | 카톡 채팅 표시 | SCR-033#8-3 |

## 보조 화면·상태

SCR-033의 다른 화면과 응답·입력·토스트 상태. 각 이미지에 해당 화면요소 번호 마킹 포함

### SCR-033 list

- Figma: [에이전트 리스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=36-788) · 번호 1, 2, 3

![SCR-033 list](assets/wireframes/SCR-033-list.png)

### SCR-033 chat

- Figma: [에이전트 채팅 - 진행 중](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=39-815) · 번호 6-1, 10, 11

![SCR-033 chat](assets/wireframes/SCR-033-chat.png)

### SCR-033 list-error

- Figma: [에이전트 리스트 - 조회 실패](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-166) · 번호 3-1

![SCR-033 list-error](assets/wireframes/SCR-033-list-error.png)

### SCR-033 chat-error

- Figma: [에이전트 채팅 - 조회 실패](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-115) · 번호 6-2

![SCR-033 chat-error](assets/wireframes/SCR-033-chat-error.png)

### SCR-033 kakao-modal

- Figma: [카톡 이동 모달](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=90-362) · 번호 2-1

![SCR-033 kakao-modal](assets/wireframes/SCR-033-kakao-modal.png)

### SCR-033 input-hover

- Figma: [사용자 입력 (hover 시)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-425) · 번호 8-1

![SCR-033 input-hover](assets/wireframes/SCR-033-input-hover.png)

### SCR-033 input-file

- Figma: [사용자 입력 (파일 첨부)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-439) · 번호 8-2

![SCR-033 input-file](assets/wireframes/SCR-033-input-file.png)

### SCR-033 input-kakao

- Figma: [사용자 입력 (카카오톡으로 전송 시)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=90-376) · 번호 8-3

![SCR-033 input-kakao](assets/wireframes/SCR-033-input-kakao.png)

### SCR-033 response-applied

- Figma: [에이전트 응답 (반영 완료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=39-838) · 번호 10-1

![SCR-033 response-applied](assets/wireframes/SCR-033-response-applied.png)

### SCR-033 undo-button-waiting

- Figma: [‘이전으로 되돌리기’ 버튼 (대기)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=74-614) · 번호 10-1-1

![SCR-033 undo-button-waiting](assets/wireframes/SCR-033-undo-button-waiting.png)

### SCR-033 response-undone

- Figma: [에이전트 응답 (되돌리기 완료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-429) · 번호 10-1-2

![SCR-033 response-undone](assets/wireframes/SCR-033-response-undone.png)

### SCR-033 response-file-failed

- Figma: [에이전트 응답 (파일 처리 실패)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=73-597) · 번호 10-2

![SCR-033 response-file-failed](assets/wireframes/SCR-033-response-file-failed.png)

### SCR-033 response-failed

- Figma: [에이전트 응답 (실패)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=41-295) · 번호 10-3

![SCR-033 response-failed](assets/wireframes/SCR-033-response-failed.png)

### SCR-033 response-waiting

- Figma: [에이전트 응답 (대기 중)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-368) · 번호 10-4

![SCR-033 response-waiting](assets/wireframes/SCR-033-response-waiting.png)

### SCR-033 response-question

- Figma: [에이전트 응답 (대기 중 질문)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=46-291) · 번호 10-5

![SCR-033 response-question](assets/wireframes/SCR-033-response-question.png)

### SCR-033 done-button-waiting

- Figma: [‘완료’ 버튼 대기 중](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-845) · 번호 10-5-2

![SCR-033 done-button-waiting](assets/wireframes/SCR-033-done-button-waiting.png)

### SCR-033 response-answered

- Figma: [에이전트 응답 (질문 이후)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-821) · 번호 10-6

![SCR-033 response-answered](assets/wireframes/SCR-033-response-answered.png)

### SCR-033 response-answered-selected

- Figma: [에이전트 응답 (질문 이후, 사용자 선택)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-831) · 번호 10-6-1

![SCR-033 response-answered-selected](assets/wireframes/SCR-033-response-answered-selected.png)

### SCR-033 response-answered-expired

- Figma: [에이전트 응답 (질문 이후, 시간 만료)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=72-855) · 번호 10-6-2

![SCR-033 response-answered-expired](assets/wireframes/SCR-033-response-answered-expired.png)

### SCR-033 response-stopped

- Figma: [에이전트 응답 (중지)](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=141-101) · 번호 10-7

![SCR-033 response-stopped](assets/wireframes/SCR-033-response-stopped.png)

### SCR-033 file-card-uploading

- Figma: [파일 카드 - 업로드 중](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=68-696) · 번호 9-2

![SCR-033 file-card-uploading](assets/wireframes/SCR-033-file-card-uploading.png)

### SCR-033 file-card-ready

- Figma: [파일 카드 - 전송 전](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=131-46) · 번호 9-3

![SCR-033 file-card-ready](assets/wireframes/SCR-033-file-card-ready.png)

### SCR-033 format-error-toast

- Figma: [형식 미준수 토스트 메세지](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=68-669) · 번호 12-1

![SCR-033 format-error-toast](assets/wireframes/SCR-033-format-error-toast.png)

### SCR-033 count-limit-toast

- Figma: [개수 초과 토스트 메세지](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=68-677) · 번호 12-2

![SCR-033 count-limit-toast](assets/wireframes/SCR-033-count-limit-toast.png)

### SCR-033 size-limit-toast

- 번호 12-3

![SCR-033 size-limit-toast](assets/wireframes/SCR-033-size-limit-toast.png)

### SCR-033 send-button-active

- Figma: [전송 버튼 - 활성화](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=80-474) · 번호 13-1

![SCR-033 send-button-active](assets/wireframes/SCR-033-send-button-active.png)

### SCR-033 send-button-stop

- Figma: [전송 버튼 - 중지](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=79-390) · 번호 13-2

![SCR-033 send-button-stop](assets/wireframes/SCR-033-send-button-stop.png)

### SCR-033 task-done-toast

- Figma: [작업 완료 토스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=69-799) · 번호 14

![SCR-033 task-done-toast](assets/wireframes/SCR-033-task-done-toast.png)

### SCR-033 task-failed-toast

- Figma: [작업 실패 토스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=141-77) · 번호 14-1

![SCR-033 task-failed-toast](assets/wireframes/SCR-033-task-failed-toast.png)

### SCR-033 selection-waiting-toast

- Figma: [경험 선택 대기 토스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=141-84) · 번호 15

![SCR-033 selection-waiting-toast](assets/wireframes/SCR-033-selection-waiting-toast.png)

### SCR-033 edit-lock-toast

- Figma: [편집 제한 토스트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=141-91) · 번호 16

![SCR-033 edit-lock-toast](assets/wireframes/SCR-033-edit-lock-toast.png)

## Section 전체 이미지

- Figma: [Section 에이전트](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=133-245)

![에이전트 Section 전체](assets/wireframes/overview.png)
