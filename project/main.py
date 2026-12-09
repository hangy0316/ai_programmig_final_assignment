# -*- coding: utf-8 -*-
"""배달주문 CSV를 읽어 정제하고 분류별로 분석한다."""
import csv
from pathlib import Path

import config


def 읽기(경로):
    with open(경로, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def 정제(행들, 설정):
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        원값 = 행.get(설정["수치열"])
        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행.get(설정["날짜열"], ""), 행.get(설정["분류열"], ""), 값))

    return 남김, 버림


def 집계(남김):
    결과 = {}
    for _, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = {"합계": 0, "건수": 0, "최댓값": 값}
        결과[분류]["합계"] += 값
        결과[분류]["건수"] += 1
        결과[분류]["최댓값"] = max(결과[분류]["최댓값"], 값)
    return 결과


def 정렬된_분류(집계결과, 기준):
    return sorted(집계결과, key=lambda 분류: -집계결과[분류][기준])


def 분석하고_출력하기(남김, 설정):
    단위 = 설정["단위"]
    결과 = 집계(남김)

    print()
    print("[분류별 합계]")
    for 분류 in 정렬된_분류(결과, "합계"):
        print("  %-12s %10s %s" % (분류, format(결과[분류]["합계"], ","), 단위))

    print()
    print("[분류별 건수]")
    for 분류 in 정렬된_분류(결과, "건수"):
        print("  %-12s %10s 건" % (분류, format(결과[분류]["건수"], ",")))

    print()
    print("[분류별 최댓값]")
    for 분류 in 정렬된_분류(결과, "최댓값"):
        print("  %-12s %10s %s" % (분류, format(결과[분류]["최댓값"], ","), 단위))

    if 남김:
        print("\n전체 평균: %.1f %s" % (sum(값 for _, _, 값 in 남김) / len(남김), 단위))
    else:
        print("\n전체 평균: 분석할 행이 없습니다")


def 내보내기(남김, 설정, 경로):
    결과 = 집계(남김)
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["분류", "합계", "건수", "최댓값", "단위"])
        for 분류 in 정렬된_분류(결과, "합계"):
            writer.writerow([
                분류,
                결과[분류]["합계"],
                결과[분류]["건수"],
                결과[분류]["최댓값"],
                설정["단위"],
            ])


def main():
    도메인 = config.설정()
    print("=== %s 분석 ===" % 도메인["이름"])

    데이터_경로 = Path(__file__).resolve().parent / 도메인["파일"]
    행들 = 읽기(데이터_경로)
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 도메인)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))
    분석하고_출력하기(남김, 도메인)

    결과_경로 = Path(__file__).resolve().parent / "output" / ("%s_분석.csv" % 도메인["이름"])
    결과_경로.parent.mkdir(exist_ok=True)
    내보내기(남김, 도메인, 결과_경로)
    print("결과 파일: %s" % 결과_경로)


if __name__ == "__main__":
    main()
