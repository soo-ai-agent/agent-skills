#!/usr/bin/env python3
"""용어집(vocabulary.yml)과 스킬 앞머리의 applies-to 를 검사해요.

사용:
  python3 scripts/check_vocabulary.py              저장소를 검사해요. 오류가 있으면 종료 코드 1
  python3 scripts/check_vocabulary.py --self-test  가짜 저장소로 이 검사 자체를 점검해요
"""

import re
import sys
import tempfile
from pathlib import Path

import yaml


TERM_ID_PATTERN = re.compile(r"[a-z0-9-]+")


def read_front_matter(path: Path) -> dict:
    # 대시보드와 같이 CRLF 줄끝도 받아요. 앞머리를 못 읽으면 ValueError 를 던져요.
    match = re.match(r"---\r?\n(.*?)\r?\n---", path.read_text(encoding="utf-8"), re.DOTALL)
    if match is None:
        return {}
    try:
        head = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        raise ValueError(f"앞머리를 YAML 로 읽지 못했어요: {error}") from error
    return head if isinstance(head, dict) else {}


def is_strings(value) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def read_terms(text: str, errors: list) -> dict:
    """남이 올린 용어집이라 모양부터 봐요. 모양이 틀린 용어는 알리고 버려요(대시보드와 같은 규칙)."""
    name = "vocabulary.yml"
    try:
        root = yaml.safe_load(text)
    except yaml.YAMLError as error:
        errors.append(f"{name}: YAML 로 읽지 못했어요: {error}")
        return {}
    if not isinstance(root, dict) or not isinstance(root.get("terms"), dict):
        errors.append(f"{name}: terms 가 용어 id 를 키로 둔 모양으로 있어야 해요")
        return {}
    terms = {}
    for term_id, term in root["terms"].items():
        if not isinstance(term_id, str) or not TERM_ID_PATTERN.fullmatch(term_id):
            errors.append(f"{name}: 용어 id {term_id} 는 소문자, 숫자, - 만 쓸 수 있어요")
            continue
        if not isinstance(term, dict) or not isinstance(term.get("label"), str) or not term["label"].strip():
            errors.append(f"{name}: 용어 {term_id} 에 label 이 없어요")
            continue
        for key in ("is-a", "aliases"):
            if term.get(key) is not None and not is_strings(term[key]):
                errors.append(f"{name}: 용어 {term_id} 의 {key} 는 글자 목록이어야 해요")
                term = {**term, key: []}
        detect = term.get("detect")
        if detect is not None and not (
            isinstance(detect, dict)
            and all(detect.get(key) is None or is_strings(detect[key]) for key in ("files", "deps", "ext"))
        ):
            errors.append(f"{name}: 용어 {term_id} 의 detect 는 files, deps, ext 글자 목록을 키로 둔 모양이어야 해요")
        terms[term_id] = term
    return terms


def find_cycle(terms: dict) -> list:
    # is-a 를 따라가다 지금 걷는 길에 있는 용어를 다시 만나면 순환이에요.
    done = set()

    def walk(term_id: str, path: list) -> list:
        if term_id in path:
            return path[path.index(term_id):] + [term_id]
        if term_id in done or term_id not in terms:
            return []
        for parent in terms[term_id].get("is-a") or []:
            cycle = walk(parent, path + [term_id])
            if cycle:
                return cycle
        done.add(term_id)
        return []

    for term_id in terms:
        cycle = walk(term_id, [])
        if cycle:
            return cycle
    return []


def check(root: Path) -> list:
    errors = []
    vocabulary_path = root / "vocabulary.yml"
    vocabulary_name = "vocabulary.yml"
    if not vocabulary_path.exists():
        return [f"{vocabulary_name}: 용어집 파일이 없어요"]
    terms = read_terms(vocabulary_path.read_text(encoding="utf-8"), errors)

    # (1) is-a 가 없는 용어를 가리킴
    for term_id, term in terms.items():
        for parent in term.get("is-a") or []:
            if parent not in terms:
                errors.append(f"{vocabulary_name}: {term_id} 의 is-a 가 없는 용어 {parent} 를 가리켜요")

    # (2) is-a 순환
    cycle = find_cycle(terms)
    if cycle:
        errors.append(f"{vocabulary_name}: is-a 가 순환해요 ({' -> '.join(cycle)})")

    # (3) alias 가 다른 용어 id 나 다른 alias 와 겹침
    alias_owner = {}
    for term_id, term in terms.items():
        for alias in term.get("aliases") or []:
            if alias in terms and alias != term_id:
                errors.append(f"{vocabulary_name}: {term_id} 의 다른 이름 {alias} 가 용어 id 와 겹쳐요")
            elif alias in terms:
                continue
            elif alias in alias_owner and alias_owner[alias] != term_id:
                errors.append(
                    f"{vocabulary_name}: 다른 이름 {alias} 를 {alias_owner[alias]} 와 {term_id} 가 함께 써요"
                )
            else:
                alias_owner[alias] = term_id

    # (4) applies-to 에 용어집에 없는 값, (5) 분류할 수 없는 스킬이 있는 그룹
    unclassified = {}
    for skill_path in sorted(root.glob("skills/*/*/SKILL.md")):
        name = skill_path.relative_to(root).as_posix()
        group = skill_path.parent.parent.name
        try:
            applies_to = read_front_matter(skill_path).get("applies-to")
        except ValueError as error:
            errors.append(f"{name}: {error}")
            continue
        # 빈 목록은 없는 것과 같아요(대시보드도 그룹 이름으로 대신해요)
        if applies_to is None or applies_to == []:
            if group not in terms:
                unclassified.setdefault(group, []).append(skill_path.parent.name)
            continue
        if not is_strings(applies_to):
            errors.append(f"{name}: applies-to 는 [용어 id, ...] 글자 목록으로 적어요")
            continue
        for value in applies_to:
            if value in terms:
                continue
            if value in alias_owner:
                errors.append(f"{name}: applies-to 의 {value} 는 다른 이름이에요. 본 이름 {alias_owner[value]} 를 쓰세요")
            else:
                errors.append(f"{name}: applies-to 의 {value} 는 용어집에 없어요")

    for group, skills in unclassified.items():
        errors.append(
            f"skills/{group}: 그룹 이름이 용어가 아니고 applies-to 도 없는 스킬이 있어요({', '.join(skills)}). "
            f"{vocabulary_name} 에 {group} 용어를 더하거나 각 스킬에 applies-to 를 적어요"
        )

    # (6) evals/<스킬> 이 없는 스킬을 가리키거나 사례(<사례>/prompt.md)가 없음
    skill_names = {path.parent.name for path in root.glob("skills/*/*/SKILL.md")}
    for cases_dir in sorted(path for path in (root / "evals").glob("*") if path.is_dir()):
        if cases_dir.name not in skill_names:
            errors.append(f"evals/{cases_dir.name}: 같은 이름의 스킬(skills/<그룹>/{cases_dir.name})이 없어요")
        elif not any(cases_dir.glob("*/prompt.md")):
            errors.append(f"evals/{cases_dir.name}: 사례가 없어요. <사례>/prompt.md 를 두세요")
    return errors


def self_test() -> None:
    base_vocabulary = {
        "version": 1,
        "terms": {
            "common": {"label": "공통", "always": True},
            "backend": {"label": "백엔드"},
            "spring": {"label": "Spring", "is-a": ["backend"]},
            "mobile": {"label": "모바일", "aliases": ["app"]},
        },
    }

    def make_repo(root: Path, vocabulary: dict, skills: dict) -> Path:
        (root / "vocabulary.yml").write_text(yaml.safe_dump(vocabulary, allow_unicode=True), encoding="utf-8")
        for skill, front_matter in skills.items():
            skill_dir = root / "skills" / skill
            skill_dir.mkdir(parents=True)
            text = "---\n" + yaml.safe_dump(front_matter, allow_unicode=True) + "---\n\n# 본문\n"
            (skill_dir / "SKILL.md").write_text(text, encoding="utf-8")
        return root

    def run(vocabulary: dict, skills: dict) -> list:
        with tempfile.TemporaryDirectory() as tmp:
            return check(make_repo(Path(tmp), vocabulary, skills))

    def with_terms(**changes) -> dict:
        terms = {term_id: dict(term) for term_id, term in base_vocabulary["terms"].items()}
        terms.update(changes)
        return {"version": 1, "terms": terms}

    def has(errors: list, text: str) -> bool:
        return any(text in error for error in errors)

    good_skills = {
        "common/a": {"name": "a"},
        "backend/b": {"name": "b", "applies-to": ["spring"]},
    }
    assert run(base_vocabulary, good_skills) == [], "올바른 저장소에서 오류가 나요"

    errors = run(with_terms(spring={"label": "Spring", "is-a": ["server"]}), good_skills)
    assert has(errors, "없는 용어 server"), errors

    errors = run(with_terms(backend={"label": "백엔드", "is-a": ["spring"]}), good_skills)
    assert has(errors, "순환"), errors

    errors = run(with_terms(backend={"label": "백엔드", "aliases": ["app"]}), good_skills)
    assert has(errors, "다른 이름 app 를"), errors
    errors = run(with_terms(backend={"label": "백엔드", "aliases": ["spring"]}), good_skills)
    assert has(errors, "용어 id 와 겹쳐요"), errors

    errors = run(base_vocabulary, {"common/a": {"name": "a", "applies-to": ["app"]}})
    assert has(errors, "본 이름 mobile 를 쓰세요"), errors
    errors = run(base_vocabulary, {"common/a": {"name": "a", "applies-to": ["web"]}})
    assert has(errors, "web 는 용어집에 없어요"), errors

    errors = run(base_vocabulary, {"misc/a": {"name": "a"}, "misc/b": {"name": "b", "applies-to": ["common"]}})
    assert has(errors, "skills/misc: 그룹 이름이 용어가 아니고") and has(errors, "(a)"), errors
    # 빈 applies-to 는 없는 것과 같아요
    errors = run(base_vocabulary, {"misc/a": {"name": "a", "applies-to": []}})
    assert has(errors, "skills/misc: 그룹 이름이 용어가 아니고"), errors

    # 남이 올린 모양 틀린 값: 멈추지 않고 오류로 알려요
    errors = run(base_vocabulary, {"common/a": {"name": "a", "applies-to": [{"x": 1}]}})
    assert has(errors, "글자 목록으로 적어요"), errors
    errors = run(with_terms(web="웹", Bad={"label": "x"}, backend={"is-a": ["spring"]}), good_skills)
    assert has(errors, "용어 web 에 label 이 없어요") and has(errors, "용어 id Bad"), errors
    assert has(errors, "용어 backend 에 label 이 없어요"), errors
    errors = run(with_terms(spring={"label": "Spring", "is-a": "backend"}), good_skills)
    assert has(errors, "is-a 는 글자 목록이어야 해요") and not has(errors, "없는 용어 b"), errors
    errors = run({"version": 1, "terms": ["common"]}, good_skills)
    assert has(errors, "terms 가 용어 id 를 키로"), errors
    # 자기 id 를 alias 로 적은 건 겹침이 아니에요(대시보드와 같아요)
    assert run(with_terms(backend={"label": "백엔드", "aliases": ["backend"]}), good_skills) == []

    def run_with_evals(evals: dict) -> list:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), base_vocabulary, good_skills)
            for path in evals:
                (root / "evals" / path).parent.mkdir(parents=True, exist_ok=True)
                (root / "evals" / path).write_text("요청\n", encoding="utf-8")
            return check(root)

    assert run_with_evals({"a/case/prompt.md": ""}) == []
    assert has(run_with_evals({"z/case/prompt.md": ""}), "evals/z: 같은 이름의 스킬"), "없는 스킬의 사례를 못 잡아요"
    assert has(run_with_evals({"a/case/graders/x.md": ""}), "evals/a: 사례가 없어요"), "빈 사례 폴더를 못 잡아요"

    print("자가 점검을 통과했어요")


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        self_test()
        return 0
    errors = check(Path(__file__).resolve().parent.parent)
    for error in errors:
        print(error)
    if errors:
        print(f"\n용어집 검사에서 오류 {len(errors)}개를 찾았어요", file=sys.stderr)
        return 1
    print("용어집 검사를 통과했어요")
    return 0


if __name__ == "__main__":
    sys.exit(main())
