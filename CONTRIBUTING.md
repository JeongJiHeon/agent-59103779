# 기여 가이드 🤝

구글 캘린더 AI 에이전트 프로젝트에 기여해주셔서 감사합니다!

## 시작하기

1. 저장소를 포크합니다
2. 새 브랜치를 생성합니다 (`git checkout -b feature/amazing-feature`)
3. 변경사항을 커밋합니다 (`git commit -m 'Add some amazing feature'`)
4. 브랜치에 푸시합니다 (`git push origin feature/amazing-feature`)
5. Pull Request를 생성합니다

## 개발 환경 설정

```bash
# 저장소 클론
git clone https://github.com/your-username/google-calendar-agent.git
cd google-calendar-agent

# 가상 환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
venv\Scripts\activate  # Windows

# 개발 의존성 설치
make dev

# 환경 변수 설정
cp .env.example .env
# .env 파일을 편집하여 필요한 값 설정
```

## 코딩 스타일

### Python 스타일 가이드

- PEP 8 준수
- Black 포맷터 사용 (line-length=100)
- isort를 사용한 import 정렬
- Type hints 사용 권장

### 코드 포맷팅

```bash
# 코드 포맷팅
make format

# 또는
black app tests
isort app tests
```

### 린팅

```bash
# 린팅 실행
make lint

# 또는
flake8 app tests
mypy app
```

## 테스트

모든 변경사항은 테스트를 포함해야 합니다.

```bash
# 전체 테스트 실행
make test

# 특정 테스트 실행
pytest tests/test_auth.py -v

# 커버리지와 함께 실행
pytest --cov=app --cov-report=html
```

## 커밋 메시지 가이드

커밋 메시지는 다음 형식을 따릅니다:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type

- `feat`: 새로운 기능
- `fix`: 버그 수정
- `docs`: 문서 변경
- `style`: 코드 포맷팅, 세미콜론 누락 등 (기능 변경 없음)
- `refactor`: 코드 리팩토링
- `test`: 테스트 추가 또는 수정
- `chore`: 빌드 프로세스 또는 도구 변경

### 예시

```
feat(agent): Add event conflict detection

Implement automatic conflict detection when creating new events.
Checks existing events in the same time range and alerts user.

Closes #123
```

## Pull Request 가이드

### PR 체크리스트

- [ ] 코드가 프로젝트의 코딩 스타일을 따름
- [ ] 변경사항에 대한 테스트 추가
- [ ] 모든 테스트 통과
- [ ] 문서 업데이트 (필요한 경우)
- [ ] CHANGELOG.md 업데이트
- [ ] 린팅 통과 (`make lint`)
- [ ] 커밋 메시지가 가이드라인을 따름

### PR 템플릿

```markdown
## 변경사항 설명

간단한 변경사항 설명을 작성해주세요.

## 관련 이슈

Closes #(이슈 번호)

## 변경 유형

- [ ] 버그 수정
- [ ] 새 기능
- [ ] Breaking change
- [ ] 문서 업데이트

## 테스트

어떻게 테스트했는지 설명해주세요.

## 체크리스트

- [ ] 코드가 스타일 가이드를 따름
- [ ] 테스트 추가 및 통과
- [ ] 문서 업데이트
```

## 버그 리포트

버그를 발견하셨나요? 다음 정보를 포함하여 이슈를 생성해주세요:

1. **버그 설명**: 무엇이 잘못되었나요?
2. **재현 방법**: 버그를 재현하는 단계
3. **예상 동작**: 무엇이 일어나야 했나요?
4. **실제 동작**: 실제로 무엇이 일어났나요?
5. **환경 정보**:
   - OS: [예: Ubuntu 20.04]
   - Python 버전: [예: 3.9.7]
   - 관련 패키지 버전
6. **스크린샷**: 가능하다면 스크린샷 첨부
7. **추가 정보**: 로그, 에러 메시지 등

## 기능 제안

새로운 기능을 제안하고 싶으신가요?

1. 먼저 이슈를 생성하여 제안을 논의해주세요
2. 제안의 배경과 목적을 설명해주세요
3. 가능하다면 구현 방법도 제시해주세요

## 문서 개선

문서 개선도 큰 기여입니다!

- 오타 수정
- 설명 개선
- 예시 추가
- 번역

## 질문이 있으신가요?

- 이슈를 생성하여 질문해주세요
- 토론이 필요한 경우 GitHub Discussions를 사용하세요

## 행동 강령

### 우리의 약속

모든 참여자에게 괴롭힘 없는 경험을 제공하기 위해 노력합니다.

### 우리의 기준

긍정적인 환경을 만드는 행동:

- 친절하고 포용적인 언어 사용
- 다른 관점과 경험 존중
- 건설적인 비판을 우아하게 수용
- 커뮤니티에 가장 좋은 것에 집중
- 다른 커뮤니티 구성원에 대한 공감

허용되지 않는 행동:

- 성적인 언어나 이미지 사용
- 트롤링, 모욕적/경멸적 댓글, 개인 또는 정치적 공격
- 공개적 또는 사적 괴롭힘
- 명시적 허가 없이 다른 사람의 개인 정보 게시
- 전문적 환경에서 부적절하다고 합리적으로 간주될 수 있는 기타 행위

## 감사합니다!

여러분의 기여가 이 프로젝트를 더 나아지게 만듭니다. 🎉
