# MATH: 통합 수학 기초 증명 및 시각 연산 스위트

유클리드(Euclid), 뉴턴(Newton), 칸토어(Cantor), 힐베르트(Hilbert), 아인슈타인(Einstein), 하이젠베르크(Heisenberg)의 핵심 수학·수리물리 이론을 대화형 전자책·형식 증명 엔진·시각화 도구로 구현한 모노레포와 독립형 수학 애니메이션 엔진(`math-video-engine`)을 함께 제공합니다.

English documentation: [`README.md`](./README.md)

## 구성 모듈

| 모듈 | 주요 이론 및 구현 | 대화형 CLI | 테스트 스위트 |
| :--- | :--- | :--- | :--- |
| **[`Euclid/`](./Euclid)** | 공리적 평면 기하, 유클리드 호제법, 소수의 무한성, 피타고라스 정리 | `python3 -m Euclid.euclid.cli serve` | `Euclid/tests` |
| **[`Newton/`](./Newton)** | 미분학·유율법(fluxions), 만유인력, 케플러 궤도 심플렉틱 적분 | `python3 -m Newton.newton.cli serve` | `Newton/tests` |
| **[`Cantor/`](./Cantor)** | 초한 집합론, 대각선 논법, 칸토어 쌍함수·삼진 집합 | `python3 -m Cantor.cantor.cli serve` | `Cantor/tests` |
| **[`Hilbert/`](./Hilbert)** | 공리적 기하학, 힐베르트 공간, 그람-슈미트 정규직교화, 23문제 | `python3 -m Hilbert.hilbert.cli serve` | `Hilbert/tests` |
| **[`Einstein/`](./Einstein)** | 로렌츠 변환, 리만 곡률 텐서, 수성 근일점 세차 운동 | `python3 -m Einstein.einstein.cli serve` | `Einstein/tests` |
| **[`Heisenberg/`](./Heisenberg)** | 행렬 역학, 정준 교환 관계 $[X, P] = i\hbar$, 조화 진동자 스펙트럼 | `python3 -m Heisenberg.heisenberg.cli serve` | `Heisenberg/tests` |
| **[`math-video-engine/`](./math-video-engine)** | 푸리에 주전원, 선형대수, 골드바흐 추측, 20종 수학 애니메이션 렌더러 | `python3 -m math_video_engine.cli --help` | `math-video-engine/tests` |

## 빠른 시작 및 검증

```bash
git clone https://github.com/omakasekim/MATH.git
cd MATH

# 6개 기초 수학 스위트(40개 단위 테스트) + CLI + HTML 도서 내보내기 일괄 검증
python3 -W error scripts/verify_all.py

# math-video-engine(83개 pytest 테스트) 포함 전체 검증
cd math-video-engine && python3 -m pip install -e ".[dev]" && pytest -W error -v
```

## 라이선스

MIT License — 자세한 내용은 [`LICENSE`](./LICENSE)를 참고하세요.
