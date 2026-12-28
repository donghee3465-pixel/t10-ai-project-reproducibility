# 과제 10 · AI 협업 프로젝트의 산출물 재검증

2026년 12월 17일 원관찰과 12월 28일 보완 검토를 담았습니다. [연구 결과 페이지](https://donghee3465-pixel.github.io/t10-ai-project-reproducibility/)에서 논문과 재현 패키지를 볼 수 있습니다.

## 원관찰 집계

1. ZIP을 풉니다.
2. Python 3에서 `python analyze.py`를 실행합니다.
3. 전체 폴더 조건에서 6건 가운데 2건(33.3%)이 기준을 충족하는지 논문 5장의 표와 대조합니다.

`observations/observations.csv`, `P1.txt`, `P2.txt`는 원관찰 자료입니다. 집계 코드는 호환성을 위해 원기록의 조건 A 0/6과 33.3%포인트 차이도 출력합니다. 조건 A의 원기록 0은 초기 수집기의 기본값입니다. 두 조건의 인과 효과를 측정한 값으로 사용할 수 없습니다. 원관찰의 두 로그는 대시보드 10/10, 다이어리 3/3입니다. 적격 실행이 기록되지 않은 사례는 검사 통과·전체 건수가 비어 있습니다.

## 보완 검토와 새 실행

| 자료 | 결과 |
| --- | --- |
| `revision/artifact_audit.csv` | 원관찰 파일 지문과 대표 파일 6/6 일치. 대표 파일만 사용한 정적 검토에서 기존 자동 검사 명령과 필수 자료를 함께 확인한 사례 0/6. |
| `revision/reruns.csv`, `revision/P1-rerun.txt` | 대시보드 10/10 통과. 종료 코드 0. |
| `revision/reruns.csv`, `revision/P2-rerun.txt` | 다이어리 2/3 통과. 저장 통합 검사 1건은 로컬 서버 연결에서 EACCES로 미완료. 테스트 실행기의 종료 코드 1. |

원 작업 폴더가 있으면 Windows와 Node.js 26에서 대시보드 폴더의 `node t05/check.cjs`, 다이어리 폴더의 `node --test tests/calendar.test.mjs tests/diary.test.mjs`를 실행할 수 있습니다. 다이어리 저장 검사는 임시 저장소 및 루프백 연결 권한이 필요합니다. 대시보드는 합성 및 보존 기록을 사용합니다. 집계 재현 패키지에는 해당 원 작업 폴더 전체가 포함되어 있지 않습니다.

대표 파일의 동일성과 보완 점검표를 다시 확인하려면 압축을 푼 폴더에서 `python revision/audit_artifacts.py "프로젝트 상위 폴더" --output artifact-audit-recheck.csv`를 실행합니다. 이 스크립트는 각 대표 파일을 개별 임시 폴더에 복사해 지문 및 알려진 명령 패턴을 확인하고, 파일 내용 검토에서 작성한 사례별 설명을 표로 기록합니다. 저장된 결과는 원관찰에 식별된 대표 파일과 일치할 때에만 출력됩니다.

## 원고와 렌더링

- `paper/manuscript.md`는 편집 가능한 논문 원고입니다.
- `paper/render_paper.py`는 ReportLab을 사용해 원고를 렌더링합니다.
- Windows의 맑은 고딕을 쓰는 환경에서는 프로젝트 루트에서 `python paper/render_paper.py paper/manuscript.md T10_Research_Paper.pdf`로 생성합니다. 다른 환경에서는 `--font`, `--bold-font`에 한글을 지원하는 TrueType 글꼴을 지정할 수 있습니다.

## 인공지능 사용과 작성자의 판단

작성자는 기존 셀프브랜딩 및 프로젝트를 연구 범위로 삼고 여러 유형을 포함하기로 결정했습니다. 초기 참가자 비교 구상은 자료를 확보할 수 있는 작업 사본 조사로 조정했습니다. 인공지능은 연구 초안과 지표 제안, 로그 정리와 보완본 편집, 공개 페이지 및 보고서 디자인에 사용했습니다.
