---
document_id: DOC-025
document_type: feature-spec
feature_id: FEAT-007
update_id: UPD-001
version_policy: legacy
version: null
source_version: null
status: deprecated
---

# 이용권 기능명세

> **폐기** · v.3([UPD-003](../../updates/UPD-003/PRD.md))에서 폐기. 이용권 폐기에 따라 이용권 거래 내역·환불 신청도 함께 폐기. v.1 출시 시에도 PG 연동 미완료로 미출시([v.1 IA](../../updates/UPD-001/IA.md#미출시-항목)). 본문은 v.1 레거시 기준으로 유지

- 기능: FEAT-007 이용권
- 상위 기획: [v.1 PRD](../../updates/UPD-001/PRD.md) — 6.1 비즈니스 모델(이용권 미출시 안내 포함), 6.2 서비스 운영 전략
- IA: [v.1 IA](../../updates/UPD-001/IA.md) — 「이용권」 최상위메뉴, 프로필의 「이용권 거래 내역」(v.1 미출시)
- 공통 화면: [FEAT-008 공통 (v.1)](../FEAT-008/spec.md) — 내비게이션 바·공통 모달·제목 수정·Footer
- 화면 설명: [screen-description.md](screen-description.md)
- 와이어프레임: [wireframe.json](wireframe.json) · 화면요소 연결: [elements.json](elements.json)
- 원문: [Figma 화면설계서 v.1 · v.1.16](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3132-4255) · [v.1.17](https://www.figma.com/design/Vhl8JjF7WTTRWFTQbhmMxM/?node-id=3308-6437)
- 원문 수집 정보: [manifest.json](manifest.json)
- 도입: v.1

## 1. 기능 개요

- 목적
  - 기능별 이용권 구매·잔여 이용권과 만료 안내
  - 이용권 거래 내역 조회와 환불 신청
- 상세 범위: SCR-023 이용권 구매, SCR-024 이용권 거래 내역, SCR-025 환불 신청
- 선택 원문: Figma 화면설계서 v.1 v.1.16·v.1.17 병합

## 2. 상세 기획

- 별도 요구사항 원문 없음. 화면별 동작은 [화면 설명](screen-description.md) 기준
