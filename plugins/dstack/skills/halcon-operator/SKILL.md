---
name: halcon-operator
description: "Look up one HALCON operator's reference page (signature, parameters, constraints, examples, related operators) from the local HALCON install, or the MVTec web reference for the same version, and summarize it in Korean. Use when the user names an operator such as find_shape_model, threshold, or vector_to_pose, or when writing HALCON code needs an exact signature, parameter order, or allowed value. For concepts and methods, use halcon-guide."
argument-hint: <operator_name>
---

# HALCON operator

Look up one operator's reference page and summarize it in Korean.

`${CLAUDE_SKILL_DIR}` is this skill's folder. If you read this file directly, use the folder that holds it.

## Look up

1. Take the operator name from `$ARGUMENTS` or the question, in HDevelop form (`find_shape_model`). Turn a .NET or C++ name into that form first: `HOperatorSet.FindShapeModel` or `HImage.Threshold` become `find_shape_model` and `threshold`.
2. Run the lookup script. Add the project's language after `hdevelop` so its signatures show too: `dotnet` for C#, `cpp`, `python`, or `c`.

   ```
   python "${CLAUDE_SKILL_DIR}/scripts/lookup.py" <operator> --lang hdevelop,dotnet
   ```

   The script reads `$HALCONROOT/doc/html/reference/operators/<operator>.html` and takes the version from the install, so the page always matches the HALCON on this machine. When the install has no HTML reference, it fetches the MVTec web reference for the same version, `https://www.mvtec.com/doc/halcon/<MMmm>/en/<operator>.html`, where 24.11 becomes `2411`. With `HALCONROOT` unset, pass the version the project uses (`--version 24.11`).
3. Read the exit code.
   - 0: the page text follows a `source:` and a `version:` line.
   - 1: no such operator in that version. The script prints close names. Offer the likely ones and look up the one meant. Never write a signature from memory.
   - 2: no source. Say that no HALCON install or version was found, and ask which version the project uses.
4. Summarize the page in Korean with the template below.

## Output template

Take signatures, parameter names, defaults, and value lists verbatim from the page. Take examples only from the page. When the page has none, write `문서에 예시 없음`.

```
## <operator> (HALCON <version>)

**시그니처**
- HDevelop: `<signature>`
- <language>: `<signature>`

**파라미터 설명**
| 파라미터 | 방향 | 타입 | 기본값·허용값 | 설명 |
|---|---|---|---|---|
| <name> | 입력/출력 (object/control) | <type> | <default; suggested or allowed values> | <한 줄 설명> |

**주요 제약사항**
- <예: 튜플 길이 관계, Restriction 항목, 입력 이미지 타입 제한, 멀티스레딩 특성>

**사용 예시**
<page example in a code block, or 문서에 예시 없음>

**관련 오퍼레이터**
- 선행: <Possible Predecessors>
- 후속: <Possible Successors>
- 대안: <Alternatives>
- 참고: <See also>

출처: <source line>
```
