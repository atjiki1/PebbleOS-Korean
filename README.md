# PebbleOS-Korean

[atjiki1/PebbleOS](https://github.com/atjiki1/PebbleOS)의 multi-link 펌웨어용 한글 언어 팩.

## 받기

[Releases](../../releases)의 `v<펌웨어>-ko`에서 받아요.

- `v<펌웨어>-bx-0.1k-full-a<판>.pbl`: 전체판 (Gothic 28 전용 큰 한글 포함)
- `...-lite.pbl`: 작은 판 (Gothic 28은 24 글자 공유)
- `untranslated.txt`: 그 펌웨어 문구 중 팩에 번역이 없는 것 (와치에 영어로 보임)

## 자동 빌드

`.github/workflows/langpack.yml`이 3시간마다 PebbleOS의 최신 `v*-multilink` 릴리스를 확인해요.
릴리스의 `pebbleos.pot`(펌웨어 문구 목록)이나 `ko_KR/tintin.po`(번역)가 바뀌면 팩을 새로 빌드해
릴리스에 올리고 Bark로 알려요. 바뀐 게 없으면 빌드하지 않아요.

## 구성

| 파일 | 내용 |
|---|---|
| `ko_KR/tintin.po` | 번역 원본. 공식 `pebbleos-translations`와 같은 형식 |
| `base/full.pbl`, `base/lite.pbl` | 글꼴 슬롯을 가져올 기준 팩 (v4.47.3 a1) |
| `build.py` | 기준 팩의 STRINGS(.mo) 슬롯만 tintin.po로 다시 만들어 새 팩을 씀 |
| `mo.py`, `crc.py`, `pofmt.py` | .mo 생성, Pebble CRC, PO 줄바꿈 |
| `EDITION` | `<펌웨어 태그> <판 번호>`. 태그가 최신 펌웨어와 다르면 판은 1 |

- 기준 팩에 있지만 tintin.po에 없는 옛 문구는 그대로 남겨요 (예전 펌웨어 대비).
- 같은 tintin.po로 빌드하면 기준 팩(a1)과 바이트 단위로 같은 파일이 나와요.
- 글꼴(글자 모양)을 바꾸려면 맥의 `pebble-c/tools/langpack` 스크립트로 새 기준 팩을 만들어 `base/`를 바꿔요.

## 번역 추가

1. `ko_KR/tintin.po`에 번역을 넣어요 (`untranslated.txt` 참고).
2. 같은 펌웨어에서 판을 올릴 때는 `EDITION`의 번호를 1 올려요.
3. `main`에 푸시하면 새 팩이 빌드돼요.

글꼴: Noto Sans CJK KR (SIL OFL)과 Pebble 원본 글꼴 기반.
