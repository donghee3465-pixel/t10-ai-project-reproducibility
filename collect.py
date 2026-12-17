"""Collect observations from the six original project folders."""
import argparse
import csv
import hashlib
import re
import subprocess
from pathlib import Path

CASES = [
    ("P1", "t05-session-b", "index.html", "데이터 대시보드·AI 인수인계",
     "t05/README.md", "CSV 다운로드·형식·값", ["node", "t05/check.cjs"]),
    ("P2", "t06-plan-do-see", "dist/server/index.js", "계획·실행 다이어리",
     "README.md", "달력·집계·저장", ["node", "--test", "tests/calendar.test.mjs", "tests/diary.test.mjs"]),
    ("P3", "t08-passkey", "dist/server/index.js", "패스키 자기소개",
     "README.md", "등록·인증", []),
    ("P4", "t09-strength-portfolio", "dist/index.html", "강점 포트폴리오",
     "", "공개 섹션·탐색", []),
    ("P5", "olympus-fate-cards", "dist/index.html", "카드 원정 게임",
     "", "카드 선택·효과·점수", []),
    ("P6", "personal-story", "dist/index.html", "개인 이야기",
     "QA.md", "목차 이동·버튼 상호작용", []),
]
NOTES = {
    "P1": "하위 README에 검사 명령과 계약이 있다. 합성·보존 데이터로 검사했다.",
    "P2": "README의 npm test에 대응하는 두 테스트 파일을 명시 실행했다.",
    "P3": "README에 빌드·호스팅 요구사항이 있다. 로컬 단독 기능 검사 명령은 확인되지 않았다.",
    "P4": "배포 HTML은 확인했다. 작업 사본에 해당 행동을 판정하는 실행 명령이 확인되지 않았다.",
    "P5": "배포 HTML과 게임 스크립트는 확인했다. 해당 행동을 판정하는 기존 실행 명령은 확인되지 않았다.",
    "P6": "QA에 수동 확인과 JavaScript 구문 검사 명령이 있다. 구문 검사는 기능 검증 기준에 해당하지 않는다.",
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--output", type=Path, default=Path("observations"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for case, folder, artifact, group, guide, claim, command in CASES:
        base = args.workspace / folder
        target = base / artifact
        if not target.is_file():
            raise FileNotFoundError(target)
        content = target.read_bytes()
        row = dict(case=case, project=folder, type=group, artifact=artifact,
                   sha256=hashlib.sha256(content).hexdigest(), bytes=len(content),
                   claim=claim, guide=guide, guide_found=int(bool(guide) and (base / guide).is_file()),
                   condition_a=0, condition_b=0, process_exit="", passed="", total="",
                   status="기능 검사 명령 미확인", command=" ".join(command), note=NOTES[case])
        if command:
            run = subprocess.run(command, cwd=base, capture_output=True,
                                 encoding="utf-8", errors="replace", timeout=60)
            (args.output / f"{case}.txt").write_text(run.stdout + run.stderr, encoding="utf-8")
            if case == "P1":
                count = re.search(r"(\d+)/(\d+) PASS", run.stdout)
                passed, total = map(int, count.groups()) if count else (0, 0)
            else:
                passed = int(re.search(r"pass (\d+)", run.stdout).group(1))
                total = int(re.search(r"tests (\d+)", run.stdout).group(1))
            passed_all = run.returncode == 0 and total > 0 and passed == total
            row.update(condition_b=int(row["guide_found"] and passed_all), process_exit=run.returncode,
                       passed=passed, total=total, status="실행 통과" if passed_all else "실행 실패")
        rows.append(row)
    with (args.output / "observations.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
