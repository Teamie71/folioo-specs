---
document_id: DOC-040
document_type: feature-spec
feature_id: FEAT-012
version: "v3.1.0-1"
source_version: null
---

# 공통 기능명세

- 기능: FEAT-012 공통
- 상위 기획: [v3.0.0 PRD](../../../updates/v3.0.0/PRD.md)
- IA: [v3.0.0 IA](../../../updates/v3.0.0/IA.md) — 전 메뉴 공통 영역(네비게이션·프로필·피드백)
- 이전 기획: [v1.0.0 공통 기능명세](../../FEAT-008-common/v1.0.0/spec.md). 옛 ID FEAT-008
- 화면 설명: [screen-description.md](screen-description.md)
- 와이어프레임: [wireframe.json](wireframe.json) · 화면요소 연결: [elements.json](elements.json)
- 원문: [Figma 화면설계서 v.3A · v.3A.3 공통 Section](https://www.figma.com/design/8xFZdRpIsZUy0amDVY8SrN/?node-id=350-61) · [Figma 화면설계서 v.3 · 공통 Section](https://www.figma.com/design/190ub4CA8flVwOniEWAXRd/?node-id=1677-1133)
- 원문 수집 정보: [manifest.json](manifest.json)
- 도입: v3.0.0

## 1. 기능 개요

- 목적
  - 서비스 전 화면에 공통으로 적용하는 인터랙션(드롭다운·모달·툴팁·카드 페이징)과 공통 영역 정의
  - 사이드바 네비게이션·랜딩페이지 네비게이션, 피드백 요청 배너·피드백 플로팅 버튼, 프로필 모달, 로그아웃·로그인 안내 모달, 안내 툴팁, 공통 오류 페이지, Footer
  - `v3.1.0` 토스트 메세지 공통 인터랙션
  - `v3.1.0` 요청 처리 실패 토스트 메세지
- 상세 범위: SCR-032 공통
- 선택 원문: Figma 화면설계서 v.3 v.3.9, Figma 화면설계서 v.3A v.3A.3(5·6 갱신, 10·토스트 메세지 공통 인터랙션 처리 추가)
- 다른 기능의 화면 설명에서 「(공통 N)」은 이 문서 SCR-032의 N번 요소

## 2. 상세 기획

- 별도 요구사항 원문 없음. 화면별 동작은 [화면 설명](screen-description.md) 기준
