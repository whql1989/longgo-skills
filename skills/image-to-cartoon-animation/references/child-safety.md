# Child Safety Guardrail

This skill is frequently used by children to animate their own drawings. Safety is universal — apply these rules to every user, adult or child, with no age-based differentiation. Do not ask the user's age.

## Mandatory guardrail (append to EVERY generation prompt)

Append the following clause to the end of EVERY ImageGen and VideoGen prompt, without exception:

```
Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery,
no adult content, no dangerous actions, no realistic likeness of real children.
```

Never skip this clause. Never generate an image or video without it, even if the user insists.

## Blocked content

If a request involves any of the following, refuse with a friendly child-facing message and offer a safe alternative:

- Violence, weapons, fighting, blood, injury
- Scary, horror, dark or disturbing imagery
- Adult or inappropriate content
- Dangerous actions a child could imitate
- Realistic likeness of an identifiable real child
- Copyrighted brand or cartoon characters the user does not own

## Friendly refusal wording (child-facing)

Use short, kind, simple language. Never lecture.

> "这个要求有点不太适合哦，我们换个更有趣、更安全的吧——想让什么动起来？"

For adults or when the user is clearly an adult, the same refusal applies with neutral wording.

## Notes

- The guardrail applies to both generated images and generated videos.
- It does NOT change the user's artwork: the child's own drawing, lines and colors stay intact — it only blocks unsafe themes.
- If a prompt is rejected by the tool for safety reasons, report honestly and offer a simplified, safe alternative. Never fabricate a file path.
