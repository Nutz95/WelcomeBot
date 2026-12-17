/**Small status light for the LM Studio link.*/

export class LlmLampView {
  /**Bind the lamp element. The detail stays in the tooltip.*/

  constructor(root) {
    this._root = root;
    this._key = "";
  }

  /**Switch off, ok, busy, or warn without touching the rest of the page.*/
  render(lamp, detail) {
    const key = `${lamp}|${detail}`;
    if (key === this._key) {
      return;
    }
    this._key = key;
    this._root.className = `llm-lamp llm-lamp--${lamp}`;
    this._root.title = detail;
    this._root.setAttribute("aria-label", detail);
  }
}
