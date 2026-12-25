import { CashMovePopup } from "@point_of_sale/app/components/popups/cash_move_popup/cash_move_popup";
import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";

patch(CashMovePopup.prototype, {
    setup() {
        super.setup(...arguments);
        this.state.dnwReasonId = false;
    },

    /** The reasons that fit the chosen direction. None: the window works as in standard Odoo. */
    get dnwReasons() {
        return (this.pos.models["dnw.pos.cash.reason"]?.getAll() || [])
            .filter((reason) => ["both", this.state.type].includes(reason.direction))
            .sort((a, b) => a.sequence - b.sequence || a.id - b.id);
    },

    get dnwReason() {
        return this.dnwReasons.find((reason) => reason.id === this.state.dnwReasonId);
    },

    get dnwNoteLabel() {
        if (!this.dnwReason) {
            return _t("Reason");
        }
        return this.dnwReason.note_required ? _t("Note (required)") : _t("Note (optional)");
    },

    dnwPickReason(reason) {
        this.state.dnwReasonId = this.state.dnwReasonId === reason.id ? false : reason.id;
    },

    onClickButton(type) {
        this.state.dnwReasonId = false;
        return super.onClickButton(...arguments);
    },

    isValidCashMove() {
        const reason = this.dnwReason;
        if (reason) {
            return (
                this.pos.isValidFloat(this.state.amount) &&
                this.pos.currency.round(this.pos.parseCurrency(this.state.amount)) > 0 &&
                (!reason.note_required || this.state.reason.trim() !== "")
            );
        }
        if (this.dnwReasons.length && !this.pos.config.dnw_allow_free_reason) {
            return false;
        }
        return super.isValidCashMove(...arguments);
    },

    async confirm() {
        if (this.dnwReasons.length && !this.isValidCashMove()) {
            return;
        }
        return super.confirm(...arguments);
    },

    /** Send the reason in the context, which also works together with other modules. */
    _getCashInOutExtraParams() {
        const result = super._getCashInOutExtraParams(...arguments);
        if (this.dnwReason) {
            const { id, name } = this.dnwReason;
            result.context = { ...result.context, dnw_cash_reason: { id, name } };
        }
        return result;
    },

    getMoveReceiptProps() {
        const result = super.getMoveReceiptProps(...arguments);
        if (this.dnwReason) {
            result.reason = [this.dnwReason.name, result.reason].filter(Boolean).join(": ");
        }
        return result;
    },
});
