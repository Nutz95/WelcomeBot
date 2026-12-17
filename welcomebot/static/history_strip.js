/**Horizontal trail of questions and the visitor's choices.*/

export class HistoryStrip {
  /**Bind the list that sits at the bottom of the page.*/

  constructor(list, emptyText) {
    this._list = list;
    this._emptyText = emptyText;
    this._key = null;
  }

  /**Redraw only when the answered turns change.*/
  render(turns) {
    const key = turns.map((turn) => `${turn.prompt}|${turn.choice_label}`).join("\n");
    if (key === this._key) {
      return;
    }
    this._key = key;
    this._list.replaceChildren();
    if (!turns.length) {
      const empty = document.createElement("li");
      empty.className = "talk-history__empty";
      empty.textContent = this._emptyText;
      this._list.append(empty);
      return;
    }
    for (const turn of turns) {
      this._list.append(this._step(turn));
    }
  }

  _step(turn) {
    const item = document.createElement("li");
    item.className = "talk-history__step";
    const question = document.createElement("span");
    question.className = "talk-history__question";
    question.textContent = turn.prompt;
    const choice = document.createElement("span");
    choice.className = "talk-history__choice";
    choice.textContent = turn.choice_label;
    item.append(question, choice);
    return item;
  }
}
