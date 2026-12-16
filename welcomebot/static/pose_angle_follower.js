/**Apply live pose samples onto the demo arm controls.*/

export class PoseAngleFollower {
  /**Follow camera arm angle when enabled; otherwise leave the slider free.*/

  constructor({ onChange }) {
    this._onChange = onChange;
    this._follow = true;
    this._live = false;
  }

  /**Wire the follow checkbox and return the initial follow flag.*/
  bind() {
    const follow = document.getElementById("arm-follow");
    this._follow = follow ? follow.checked : false;
    if (follow) {
      follow.addEventListener("change", () => {
        this._follow = follow.checked;
        if (!this._follow) {
          this._live = false;
          this._setArmInputsDisabled(false);
        }
      });
    }
    return this._follow;
  }

  /**True while camera follow is enabled.*/
  get follow() {
    return this._follow;
  }

  /**Apply one /api/gesture payload when follow is on.*/
  onPose(payload) {
    if (!this._follow || payload.kind !== "pose") {
      return;
    }
    const armVisible = payload.arm_visible === true;
    let angle = 0;
    if (armVisible && typeof payload.arm_angle_deg === "number") {
      angle = Math.max(-90, Math.min(90, payload.arm_angle_deg));
    }
    this._live = true;
    this._setArmInputsDisabled(true);
    this._syncArmControls(armVisible, angle);
    this._onChange({ armVisible, angle });
  }

  _syncArmControls(armVisible, angle) {
    const visible = document.getElementById("arm-visible");
    const angleInput = document.getElementById("arm-angle");
    if (visible) {
      visible.checked = armVisible;
    }
    if (angleInput) {
      angleInput.value = String(Math.round(angle));
    }
  }

  _setArmInputsDisabled(disabled) {
    const visible = document.getElementById("arm-visible");
    const angle = document.getElementById("arm-angle");
    if (visible) {
      visible.disabled = disabled;
    }
    if (angle) {
      angle.disabled = disabled;
    }
  }
}
