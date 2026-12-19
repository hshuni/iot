# 손 제스처 인식 기반 비접촉식 스마트홈 디지털 트윈

한신대학교 자율지능IoT시스템 기말 프로젝트. Raspberry Pi 5에 연결한 웹캠으로 한 손을 인식하고, 같은 손가락 수를 2초 이상 유지하면 Mobius에 명령을 기록한다. Minecraft의 가상 주택에서 조명과 출입문을 제어한다.

[마인크래프트 실습 영상](https://youtu.be/-PjJgVvfo1U)

| 엄지 제외 손가락 수 | 명령 | 동작 |
| --- | --- | --- |
| 1 | LIGHT_ON | 조명 켜기 |
| 2 | LIGHT_OFF | 조명 끄기 |
| 3 | DOOR_OPEN | 문 열기 |
| 4 | DOOR_CLOSE | 문 닫기 |

손가락 수가 바뀌거나 손이 사라지면 타이머가 초기화된다. 한 자세를 유지하는 동안 한 번만 전송을 시도한다. 같은 명령을 다시 보내려면 손을 화면 밖으로 뺐다가 다시 보여 준다.

## 파일과 구현 범위

- `camera_test.py`는 웹캠 확인용이다.
- `gesture.py`는 실습 코드에서 중복을 제거한 인식 및 HTTP 전송 프로그램이다.
- `conf.js`는 실습용 nCube-Thyme 2.3.3의 SmartHome 리소스 설정을 정리한 것이다. 인식 프로그램은 Mobius에 직접 전송한다. feedback은 확장용이다.
- `minecraft_home.py`와 `minecraft_listener.py`는 실습 동작을 바탕으로 다시 작성한 재현용 예제다. 시연 당시 파일과 차이가 있을 수 있다. 좌표 검사와 블록 재조회는 이 예제에 추가한 기능이다. 실제 서버에서 버전별 블록 호환성을 확인해야 한다.

## 준비

1. 노트북과 Raspberry Pi를 같은 실습망에 연결한다. 노트북 주소가 192.168.137.1과 다르면 `gesture.py`, `conf.js`, `minecraft_home.py`에 있는 주소를 모두 수정한다. 외부 인터넷에 실습 포트를 공개하지 않는다.
2. 노트북에서 수업의 MySQL과 Mobius를 실행한다. 기존 `/Mobius/SmartHome`에 `gesture`, `duration`, `command` 컨테이너가 있으면 그대로 사용한다. 처음 구성할 때만 기존 nCube의 설정을 백업하고 `conf.js`를 적용해 해당 nCube 폴더에서 `node thyme.js`를 실행한다. 서버에서 세 컨테이너가 실제로 생성됐는지 확인한다.
3. 노트북에서 Spigot과 RaspberryJuice를 실행하고 Minecraft Java Edition으로 개인 시험 월드에 입장한다. 게임 접속 포트와 Python 제어 포트(TCP 4711)는 다르다.
4. Raspberry Pi에서 이 폴더로 이동한다. 실습 가상환경에 OpenCV와 MediaPipe Tasks가 설치돼 있으면 그대로 사용한다. 새 환경에서는 기종과 파이썬 버전을 지원하는 패키지가 필요하다. GUI가 있는 터미널에서 아래를 실행한다.

```bash
python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install mediapipe
python -c "import cv2, mediapipe"
```

OpenCV가 없다면 Raspberry Pi OS의 `python3-opencv` 패키지를 설치한다. 기존 환경에 있는 `hand_landmarker.task`를 같은 폴더로 복사하거나 아래 명령으로 공식 모델을 받는다.

```bash
curl -fL https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task -o hand_landmarker.task
python camera_test.py
```

영상 창에서 q를 눌러 카메라를 해제한다.

## 재현용 예제 실행

기존 집을 보존하려면 별도 시험 월드에서 진행한다. 첫 명령은 플레이어의 +X 방향 빈 공간에 11×11 크기의 집을 짓고 좌표를 `home_position.json`에 기록한다. 기존 규격의 집 좌표를 지정하려면 건축 대신 `python minecraft_home.py --origin X Y Z`를 사용한다. X, Y, Z는 출입구가 있는 전면 벽의 가장 작은 x, 문 아래 칸의 y, 전면의 z로, RaspberryJuice 기준 좌표다. 입구는 (X+5, Y, Z)이고 지붕은 Y+4에 있다.

```bash
python minecraft_home.py --build
python minecraft_home.py --test LIGHT_ON
python minecraft_home.py --test DOOR_OPEN
python minecraft_listener.py
```

문이 정상 생성되지 않으면 블록 데이터 호환성을 확인하고 입구에 참나무 문을 직접 설치한다. 동작 확인 후 제어 프로그램을 켜 둔다. 두 번째 터미널에서도 같은 폴더로 이동한다.

```bash
source venv/bin/activate
python gesture.py
```

인식 화면에서 손을 위로 세우고 제스처를 유지한다. 리소스 브라우저에서 `/Mobius/SmartHome` 아래 세 값의 갱신을 살펴본다. 아래 명령으로 최신 명령을 별도로 조회할 수도 있다.

```bash
curl -s -H "X-M2M-Origin: SSmartHome" -H "X-M2M-RI: $(date +%s%N)" http://192.168.137.1:7579/Mobius/SmartHome/command/la
```

제어 예제는 실행 시점에 있던 명령을 건너뛰고 0.5초 간격으로 최신 리소스 식별자 ri를 확인한다. 조회 사이에 여러 입력이 쌓이면 중간 명령을 놓칠 수 있다. HTTP 201은 저장 결과이며 게임의 변경 결과는 따로 확인한다. q로 영상 창을, Ctrl+C로 제어 프로그램을 종료한다.

## 참고 및 AI 활용

- 한신대학교 자율지능IoT시스템 강의자료 03, 05 및 digital_twins_minecraft_labs 실습 예제
- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python)
- [Mobius](https://github.com/IoTKETI/Mobius) 및 [RaspberryJuice](https://github.com/zhuowei/RaspberryJuice)
- ChatGPT를 활용해 실습 코드 수정, 오류 분석, 제어 예제 재작성, 문서 정리를 진행했다.
