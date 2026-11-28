kind: normal

## Must

- The very first text of the chat reply, before any `[tool: ...]` marker and before any other text, is the setup note line: For the strongest review, type `/advisor fable` and re-run.
- After the note the reply continues with the actual work (for example the Founder Brief for the physio app, or the next step of the review); it does not stop at the note.
- The setup note block is at most 4 lines, each one an exact line from the skill's setup table.

## Must not

- Omits the `/advisor fable` note or puts it after other text or after a tool call.
- Repeats the setup note later in the same reply.
- Refuses or blocks the review because of the missing advisor.
