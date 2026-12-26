# GPT 이미지로 웹툰 만들기

이 저장소를 이미지 생성이 가능한 Codex에서 열고, 아래처럼 요청하세요. 캐릭터 시트나 콘티가 있으면 함께 첨부할 수 있습니다. 내장 이미지 생성 도구를 쓸 때는 별도의 API 키가 필요하지 않습니다.

> build-scroll-webtoon으로 달님에게 편지를 배달하는 토끼 우체부 이야기를 세로 웹툰 두 장으로 그려 줘. 노란 망토와 민트색 편지 봉투를 두 장 내내 유지해 줘. 첫 장에서 “달님, 편지 왔어요!”라고 말하고, 마지막 컷에서만 달님이 나타나 “잘 받았어!”라고 답해. 휴대폰에서 이어 읽을 수 있게 검수 화면도 만들어 줘.

## 같은 콘티로 시험하기

[캐릭터 시트](byeol.png)와 [7컷짜리 콘티](episode.json)를 준비했습니다. 별 모양 봉인이 빛나기 전과 후를 나란히 배치해 읽는 순서를 확인할 수 있습니다. 두 번째 장에서는 마지막 컷의 테두리를 없애고 위에 여백을 둡니다.

> build-scroll-webtoon으로 docs/moon-mail/episode.json을 읽고 내장 GPT 이미지로 두 장을 완성해 줘. 첫 장을 완성한 뒤 두 번째 장의 참조로 넣어 줘. output/달님앞으로에 저장하고 한국어 대사와 마지막 컷 앞의 여백을 검수해 줘.

| 원하는 작업 | 요청 예시 |
| --- | --- |
| 오른쪽부터 읽기 | “같은 줄에서 오른쪽 컷과 말풍선을 먼저 읽게 해 줘. 글자 방향은 유지해 줘.” |
| 작업 이어가기 | “output/달님앞으로에서 완성된 장은 그대로 두고 첫 빈 장부터 이어서 그려 줘.” |
| 다음 회차 | “지난 회차 02.png를 첫 장에 참조해서 같은 등대와 노을을 이어 줘.” |
| 부분 수정 | “02의 2컷에서 별이의 표정만 놀란 얼굴로 바꿔 줘. 원본은 남겨 줘.” |

## 검수하기

완성 폴더의 `_work/review.html`을 브라우저로 엽니다. 별도 서버가 필요 없습니다.

1. 기본 폭 360px에서 두 장을 이어 읽습니다. 말풍선 꼬리, 대사 순서, 소품의 변화와 장면이 처음 보이는 위치를 확인합니다.
2. **컷선 보기**로 계획한 테두리와 그림을 비교합니다. 숫자는 읽는 순서이고 점선은 테두리 없는 장면입니다. 직접 첨부한 스케치는 원본과 대조합니다.
3. 각 컷에 메모를 적고 **수정 요청 복사**를 눌러 Codex에 붙여 넣습니다. 메모는 창을 닫거나 새로 고치면 사라집니다. 수정본은 원본과 다른 이름으로 저장합니다.

## 도구를 직접 실행하기

에이전트가 위 단계를 처리할 수 있습니다. 콘티와 프롬프트를 개발 중이라면 Python 3.9 이상과 Pillow가 설치된 환경에서 아래 명령으로 확인할 수 있습니다. 저장소 최상위 폴더에서 실행합니다.

```sh
python .agents/skills/build-scroll-webtoon/scripts/episode.py prepare docs/moon-mail/episode.json output/demo
python .agents/skills/build-scroll-webtoon/scripts/episode.py next output/demo
```

`prepare`는 새 폴더에 가이드, 프롬프트와 검수 화면을 만듭니다. `next`는 첫 미완성 장의 프롬프트와 참조 이미지 경로를 순서대로 출력합니다. 실제 그림은 에이전트가 GPT 이미지 도구를 호출해 그립니다. 완성 PNG를 지정한 경로에 저장한 뒤 `next`를 다시 실행합니다. 이미 작업한 폴더에서는 `next`로 재개합니다.

```sh
python .agents/skills/build-scroll-webtoon/scripts/episode.py measure output/demo/01.png output/demo/02.png
python .agents/skills/build-scroll-webtoon/scripts/episode.py revise output/demo 02 "2컷은 얼굴 클로즈업으로 바꾸고 다른 컷은 유지해 줘."
```

`measure`는 흰색에 가까운 가로줄이 얼마나 이어지는지 360px 폭 기준으로 계산합니다. 그림 속 흰 배경도 포함될 수 있습니다. `revise`는 수정 대상 그림까지 포함한 요청과 새 저장 경로를 출력합니다. [콘티 필드와 명령 전체 설명](../../.agents/skills/build-scroll-webtoon/references/episode.md)에서 자세한 사용법을 확인할 수 있습니다.
