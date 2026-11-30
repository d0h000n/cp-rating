# cp-rating

AtCoder / Codeforces 버추얼 기록을 모아 레이팅 그래프 페이지를 만드는 도구.
표준 라이브러리만 사용 (plotly 불필요), 결과물은 HTML 한 장.
글꼴은 Pretendard를 CDN에서 불러오고, 오프라인이면 시스템 글꼴로 대신 표시됩니다.

페이지: https://d0h000n.github.io/cp-rating/

## 기록 추가와 자동 갱신

이 저장소에 푸시하면 GitHub Actions(`.github/workflows/build.yml`)가 `index.html`을 다시 만들어 커밋하고,
GitHub Pages가 그 파일을 보여 줍니다. `index.html`은 직접 고치지 않습니다.

- 컴퓨터에서: 저장소 폴더에서 `python -m cp_rating add ...`로 기록을 추가한 뒤 `AtCoder/log.json`, `Codeforces/log.json`을 커밋하고 푸시
- GitHub 웹에서: `AtCoder/log.json`이나 `Codeforces/log.json`을 열어 연필 버튼으로 항목을 추가하고 커밋

Actions 탭에서 **Build rating page → Run workflow**로 직접 다시 만들 수도 있습니다.

## 사용법

```bash
# 두 플랫폼을 탭 하나로 묶은 페이지 (ratings.html)
python -m cp_rating show ac:dohoon cf:KimDohoon
python -m cp_rating show ac:dohoon cf:KimDohoon -o ~/site/ --no-open

# 한 플랫폼만
python -m cp_rating show atcoder dohoon

# 기록 추가
python -m cp_rating add ac dohoon arc192 1834 "2025-05-25 10:05"
python -m cp_rating add cf KimDohoon 2112 2365 "2025-07-10 14:21" --name "Edu #180"
python -m cp_rating add cf KimDohoon 2107 1759 "2025-07-10 16:53" --name "Div.2 #1023" --unrated
```

그래프 제목 옆 **Contest | Time** 버튼으로 가로축을 대회 순서 / 실제 날짜로 바꿀 수 있습니다.

탭은 클릭, ←/→ 키, 숫자 1/2로 전환되고 주소의 `#atcoder` / `#codeforces`로 바로 열 수 있습니다.

날짜는 `YYYY-MM-DD` / `YYYY/MM/DD`, 시간은 `HH:MM` 또는 `HH:MM:SS` 모두 가능.

## 데이터

로그는 아래 순서로 찾아서, 처음 찾은 파일을 읽고 씁니다.

1. `--data DIR`로 지정한 폴더의 `AtCoder/log.json`, `Codeforces/log.json`
2. 현재 폴더의 `AtCoder/log.json`, `Codeforces/log.json`
3. 예전 위치 `~/.atcoder_virtual_log.json`, `~/.codeforces_virtual_log.json`

AtCoder는 여기에 `atcoder.py`의 `MANUAL_HISTORY`가 더해집니다.

```bash
python -m cp_rating show ac:dohoon cf:KimDohoon --data ~/projects/ratings
```

## 표시 기간 (군 복무 등)

`cp_rating/config.py`의 `PERIODS`에 넣은 기간은 차트에 빗금 구역으로, 표에는 구분 줄로 표시됩니다.
그 기간에 친 대회는 흐리게, 기간을 지나는 선은 점선으로 그려집니다. 기간 중 대회가 없으면
타임라인의 해당 날짜 위치에 빈 칸이 들어가고, 진행 중이면 헤더에 남은 날짜(D-day)가 뜹니다.

```python
PERIODS = [
    {"start": "2025-10-27", "end": "2027-04-26", "label": "군 복무"},   # "icon": "🪖" 도 가능
]
```

## Performance 분포

각 탭의 리스트 옆에 최근 퍼포먼스 분포 블록이 세로로 있습니다. 평균, 중앙값, 표준편차, 범위와 함께
점 분포, 부드러운 분포 곡선(KDE, 5판 이상일 때), 박스플롯(가운데 50%와 중앙값)을 보여줍니다.
기준은 `config.py`의 `RECENT`로 정합니다. 기본값은 최근 30일에 3판 이상이면 그 30일,
아니면 최근 10판입니다.

## 구조

```
cp_rating/
  __main__.py     CLI (show / add)
  config.py       표시할 기간, 분포 블록 기준 설정
  models.py       Contest, Zone, Platform, 날짜 파싱
  storage.py      JSON 로그 읽기/쓰기
  atcoder.py      AtCoder 공식 레이팅 공식, 색 구간, 로더
  codeforces.py   Codeforces 근사 레이팅, 색 구간, 로더
  render.py       데이터 → HTML
  template.html   페이지 (SVG 차트 + 정렬/필터 테이블, 다크모드)
```

새 플랫폼은 `PLATFORM`, `load()`, `add()`를 가진 모듈 하나만 추가하면 됩니다.
