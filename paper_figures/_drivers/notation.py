"""Figure notation: the Proposed column of notation_proposal.tex.

The model-tag superscript is NOT applied: each figure covers one model, named in its
caption, which the proposal permits. Terms the proposal keeps as words appear in no map
here (feature set, quadratic mode, include bias, trial random seed, count, trial).
"""
PARAM = {
    "reservoir size":      r"$N_r$",
    "spectral radius":     r"$\rho$",
    "input scaling":       r"$\gamma_{\mathrm{in}}$",
    "leaking rate":        r"$\alpha$",
    "sparsity":            r"$\kappa$",
    "washout steps":       r"$N_w$",
    "log10 ridge alpha":   r"$\log_{10}\beta$",
    "context steps":       r"$K$",
    "delay spacing":       r"$S$",
    "hidden dimension":    r"$N_h$",
    "depth":               r"$N_L$",
    "log10 learning rate": r"$\log_{10}\eta$",
    "beta multistep":      r"$\lambda_{\mathrm{ms}}$",
    "lambda physics":      r"$\lambda_{\mathrm{phy}}$",
    "multistep horizon":   r"$H_{\mathrm{ms}}$",
    # NOT in notation_proposal.tex, which keeps this one as words. Added because
    # "trial random seed" stacked plus its x10^7 offset does not fit a 0.22 in
    # cell. zeta is unused in the manuscript and in the proposal. Needs a row in
    # the table and a sentence in the caption.
    "trial random seed":   r"$\zeta$",
    # FIGURE-ONLY shorthand for NGRC's categorical settings, defined in the caption
    # and NOT added to the paper's notation: these are configuration choices, not
    # quantities, and notation_proposal.tex keeps them as words on purpose.
    #   F  feature set      (Full / Lin+quad)
    #   Q  quadratic mode   (diag / pair)
    # "include bias" stays a word: it is already short, and B is taken by the
    # minibatch index set in the proposal.
    "feature set":         r"$\mathcal{F}$",
    "quadratic mode":      r"$\mathcal{Q}$",
    "include bias":        r"bias",
}

def axis_text(s):
    if not s:
        return s
    t = " ".join(str(s).split("\n")).strip()
    low = t.lower()
    if "surrogate validation horizon" in low:
        return r"$\hat{T}_h$"
    if "validation horizon" in low:          # covers "best-so-far validation horizon"
        return r"$T_h$"
    if low == "optimizer trial":
        return "trial"
    if "candidate (search rank)" in low:
        return r"$j$"
    if "relative" in low and "error" in low:
        return r"$e_\ell$"
    return s

def fix_figure(fig):
    for ax in fig.axes:
        for get, set_ in ((ax.get_xlabel, ax.set_xlabel), (ax.get_ylabel, ax.set_ylabel)):
            old = get(); new = axis_text(old)
            if new != old:
                set_(new)
    return fig
