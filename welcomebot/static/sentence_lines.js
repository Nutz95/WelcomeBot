/**Split visitor copy so each sentence can sit on its own line.*/

export function sentenceLines(text) {
  const parts = text
    .split(/(?<=[.!?])\s+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0);
  if (parts.length === 0) {
    return [text];
  }
  return parts;
}

/**Replace a parent's children with one span per sentence.*/
export function fillLines(parent, text) {
  parent.replaceChildren();
  for (const line of sentenceLines(text)) {
    const row = document.createElement("span");
    row.className = "prompt-line";
    row.textContent = line;
    parent.append(row);
  }
}
