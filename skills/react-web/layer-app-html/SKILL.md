---
name: layer-app-html
description: >-
  HTML 진입 파일 `index.html` 의 작성 규칙.  
  `index.html` 을 쓰거나 고치거나 리뷰할 때 사용한다.
  브라우저가 JS 를 실행하기 전에 읽는 이 파일에 무엇을 두고, 무엇을 앱 코드로 보내는지 정한다.
  "index.html 고쳐도 되나", "head 에 넣기", "meta 추가", "파비콘", "title", "첫 화면 깜빡임", "다크 테마 깜빡임",
  "noscript", "preload", "외부 script 넣기", "%VITE_" 요청에도 사용한다.
applies-to: [react-web]
---

# HTML 진입

`index.html` 은 사용자가 주소를 열면 브라우저가 가장 먼저 받는 파일이다.  
`index.html` 은 그 JS 를 불러오고, JS 가 돌기 전에 꼭 있어야 하는 몇 가지만 정한다.

**`index.html` 은 최대한 고치지 않는다.**  
이 파일에 적은 코드는 앱 코드 밖에 있어서 **타입 검사**와 **테스트**가 확인하지 못하고,  
앱 코드가 그 존재를 모른 채 같은 일을 또 하게 된다. 화면에 관한 일은 거의 모두 앱 코드(React)에서 한다.

## 용어

| 낱말          | 뜻                                                                                               |
|---------------|--------------------------------------------------------------------------------------------------|
| React         | 이 앱이 화면을 그리는 데 쓰는 라이브러리. 화면을 코드(컴포넌트)로 만들고 상태에 맞춰 다시 그린다 |
| `#root`       | `index.html` 안의 빈 `<div id="root">`. React 가 화면을 그려 넣는 자리다                         |
| 진입 script   | `index.html` 이 부르는 `/src/main.tsx`. 여기서 앱이 시작한다                                     |
| Vite          | 개발 서버와 빌드 도구. `index.html` 을 읽고 진입 script 부터 따라가며 앱 파일을 묶는다           |
| 빌드          | 배포용 파일을 만드는 일. 결과는 `dist/` 에 나온다                                                |
| 인라인 script | 파일로 따로 두지 않고 `<script>` 태그 안에 바로 적은 JS                                          |
| `<head>`      | 화면에 보이지 않는 문서 정보(인코딩, 제목, 아이콘)를 적는 곳                                     |

출처: [React `createRoot`][createRoot], [Vite `index.html` 과 프로젝트 루트][vite-index]

## 한눈에

- 맡는 파일: `index.html` 하나.
- 하는 일: 문서의 기본 정보(글자 인코딩, 모바일 화면 크기, 언어, 탭 아이콘, 탭 제목)를 정하고, React 가 그릴 빈 자리와 앱을 시작하는 script 를 둔다.
- 꼭 지킬 것:
  - `index.html` 은 최대한 고치지 않는다.
  - 아래 「꼭 있는 항목」 만 둔다. 이 항목은 지우거나 옮기지 않는다.
  - 「앱 코드로 보내는 것」 은 이 파일에 두지 않는다.

## 맡는 파일

### 꼭 있는 항목

`index.html` 에는 아래 항목만 둔다. 모두 앱 코드가 대신할 수 없거나, 앱 코드가 돌기 전에 있어야 하는 것이다.

| 항목                                         | 하는 일                                     | 왜 HTML 에 두는가                                          |
|----------------------------------------------|---------------------------------------------|------------------------------------------------------------|
| `<!doctype html>`                            | 브라우저가 최신 표준대로 화면을 그리게 한다 | 문서 맨 앞에만 쓸 수 있다                                  |
| `<html lang="ko">`                           | 문서가 한국어라고 알린다                    | 화면 읽기 프로그램과 번역기가 JS 보다 먼저 읽는다          |
| `<meta charset="UTF-8">`                     | 글자를 어떤 방식으로 읽을지 정한다          | 문서 앞쪽에서 정해야 한글이 깨지지 않는다                  |
| `<meta name="viewport">`                     | 모바일에서 화면 너비와 확대 배율을 정한다   | 화면을 처음 배치하기 전에 정해야 한다                      |
| `<link rel="icon">`                          | 브라우저 탭의 작은 아이콘(파비콘)           | 탭은 앱 화면 밖이라 앱 코드가 그리지 않는다                |
| `<title>`                                    | 탭에 보이는 기본 제목                       | 앱이 뜨기 전 잠깐 보인다. 화면마다 제목은 앱 코드가 바꾼다 |
| `<div id="root"></div>`                      | React 가 화면을 그려 넣을 빈 자리           | `src/main.tsx` 가 이 id 로 자리를 찾는다                   |
| `<script type="module" src="/src/main.tsx">` | 앱을 시작한다                               | Vite 가 이 줄을 보고 앱 파일을 묶는다                      |

출처: [MDN `<meta>`][mdn-meta], [MDN viewport][mdn-viewport], [Vite `public` 폴더][vite-public]

```html
<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <title>앱 이름</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- `lang` 은 처음 값만 여기서 정한다. 사용자가 언어를 바꾸면 앱 코드가 `<html lang>` 을 바꾼다.
- `#root` 는 `<div id="root"></div>` 처럼 안을 비워 둔다.
  - React 는 화면을 그릴 때 `#root` 안에 있던 것을 모두 지우고 자기가 그린 화면으로 바꾼다.  
    그래서 여기에 무엇을 적어도 앱이 뜨는 순간 사라지고, 적은 코드는 쓸모가 없어진다.
- 파비콘 같은 그림 파일은 `public/` 폴더에 두고 `/파일이름` 으로 가리킨다. 빌드할 때 이름이 바뀌지 않고 그대로 복사된다.

### 앱 코드로 보내는 것

아래는 `index.html` 에 두지 않는다. 앱 코드에서 하면 타입 검사와 테스트가 확인하고, 필요한 화면에서만 동작한다.

| 넣고 싶은 것                                    | 둘 곳                                                                       |
|-------------------------------------------------|-----------------------------------------------------------------------------|
| 화면마다 다른 탭 제목, 설명(`<meta>`), `<link>` | 그 화면의 컴포넌트가 `<title>`, `<meta>`, `<link>` 를 그린다                |
| 사용 중에 바뀌는 테마나 언어의 `<html>` 반영    | 그 설정을 가진 앱 코드가 바꾼다                                             |
| 앱 전체에 쓰는 CSS, 글꼴                        | `src/main.tsx` 에서 import 한다                                             |
| 외부 script(분석 도구 등)                       | npm 패키지로 설치해 import 하거나, 쓰는 화면이 열릴 때 앱 코드에서 불러온다 |
| `<style>` 블록, `style="..."` 속성              | CSS 파일                                                                    |

출처: [React `<title>`][title], [React `<meta>`][meta], [React `<link>`][link], [React Effects][effects]

```html
<!-- 피할 형태 - 한 화면에만 필요한 설명과 외부 script 를 HTML 에 넣었다 -->
<head>
  <meta name="description" content="노드 목록" />
  <script src="https://example.com/analytics.js"></script>
</head>
```

## 모르는 것

- 앱 코드. 이 파일은 `/src/main.tsx` 하나만 부르고, 그 뒤 무엇이 그려지는지 모른다.
- 화면 목록, 화면마다의 제목, 사용 중에 바뀌는 테마와 언어.

## 위아래와 잇는 자리

- 아래: `src/main.tsx` 가 `#root` 를 찾아 React 로 화면을 그린다.
- `#root` 의 id 를 바꾸면 `src/main.tsx` 의 `getElementById("root")` 도 같은 변경에서 고친다. 둘이 다르면 화면이 빈다.

## 판단 기준

무언가를 `index.html` 에 더하고 싶으면 아래 순서로 본다.

1. 「앱 코드로 보내는 것」 표에 있으면 HTML 에 두지 않고 그 자리로 보낸다.
2. 표에 없으면 HTML 에 두지 않고 사용자에게 알린다.

꼭 있는 항목의 값(탭 제목, 파비콘 파일, 처음 `lang`)을 바꾸는 것은 더하는 것이 아니다. 요청이 있으면 그 값만 고친다.

## 작업 순서

1. `index.html` 에서 바뀐 줄을 「꼭 있는 항목」 표와 한 줄씩 맞춰 본다. 표에 없는 줄은 두지 않는다.
2. 아래 「끝내기 전 검사」 명령을 실행한다.
3. 빌드한 뒤 `dist/index.html` 을 열어, `/src/main.tsx` 줄이 빌드가 만든 JS 파일 이름으로 바뀌어 있는지 본다.

완료 기준: 검사 명령의 마지막 줄이 "통과" 다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 괄호 안에서만 저장소 루트로 옮겨 가고, index.html 이 없으면 멈춘다
# 마지막 줄이 "통과" 면 끝이다. "실패" 면 그 위의 "없음" 줄과 "들어 있다" 줄을 고친다
(
cd "$(git rev-parse --show-toplevel)" || exit 1
[ -f index.html ] || { echo "실패: index.html 이 없어 검사하지 못했다"; exit 1; }
failed=0
for pattern in '<!doctype html>' '<html lang=' '<meta charset=' 'name="viewport"' 'rel="icon"' '<title>' \
  '<div id="root"></div>' 'type="module" src="/src/main.tsx"'; do
  if grep -qiF "$pattern" index.html; then
    echo "있음: $pattern"
  else
    echo "없음: $pattern - 꼭 있는 항목이 빠졌다"
    failed=1
  fi
done
forbidden_pattern='<style|style="|<script>|<script src=|<noscript|rel="pre(load|connect)"'
forbidden_pattern="$forbidden_pattern"'|name="(description|theme-color|color-scheme)"|%[A-Z_]+%'
forbidden=$(grep -nE "$forbidden_pattern" index.html)
if [ -n "$forbidden" ]; then
  echo "들어 있다: 앱 코드로 보낼 것이 index.html 에 있다"
  echo "$forbidden"
  failed=1
fi
if grep -qF 'getElementById("root")' src/main.tsx; then
  echo "있음: src/main.tsx 가 같은 id(root) 로 #root 를 찾는다"
else
  echo "없음: src/main.tsx 가 getElementById(\"root\") 로 찾지 않는다 - 두 파일의 id 를 맞춘다"
  failed=1
fi
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                       | 어긋나는 규칙                         |
|------------------------------------------------------------|---------------------------------------|
| 꼭 필요하지 않은 변경이 `index.html` 에 있다               | `index.html` 은 최대한 고치지 않는다  |
| 꼭 있는 항목이 지워졌거나 진입 script 경로가 바뀌었다      | 꼭 있는 항목은 지우거나 옮기지 않는다 |
| 인라인 script, `<noscript>`, preload 가 더해졌다           | 꼭 있는 항목만 둔다                   |
| 한 화면용 `<meta>`, 외부 script, `<style>` 이 있다         | 앱 코드로 보내는 것                   |
| `#root` 안에 마크업이 있다                                 | `#root` 는 비워 둔다                  |

[createRoot]: https://react.dev/reference/react-dom/client/createRoot
[title]: https://react.dev/reference/react-dom/components/title
[meta]: https://react.dev/reference/react-dom/components/meta
[link]: https://react.dev/reference/react-dom/components/link
[effects]: https://react.dev/learn/synchronizing-with-effects
[vite-index]: https://vite.dev/guide/#index-html-and-project-root
[vite-public]: https://vite.dev/guide/assets#the-public-directory
[mdn-meta]: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta
[mdn-viewport]: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/viewport
