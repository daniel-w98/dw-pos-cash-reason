import { CashMovePopup } from "@point_of_sale/app/components/popups/cash_move_popup/cash_move_popup";
import { DataServiceOptions } from "@point_of_sale/app/models/data_service_options";
import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";

// Let the till remove archived reasons from its cache.
patch(DataServiceOptions.prototype, {
    get cleanupModels() {
        return [...super.cleanupModels, "dnw.pos.cash.reason"];
    },
});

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
                this.env.utils.isValidFloat(this.state.amount) &&
                this.pos.currency.round(this.env.utils.parseValidFloat(this.state.amount)) > 0 &&
                (!reason.note_required || this.state.reason.trim() !== "")
            );
        }
        if (this.dnwReasons.length && !this.pos.config.dnw_allow_free_reason) {
            return false;
        }
        return super.isValidCashMove(...arguments);
    },

    async confirm() {
        const reason = this.dnwReason;
        if (this.dnwReasons.length && !this.isValidCashMove()) {
            return;
        }
        if (!reason) {
            return super.confirm(...arguments);
        }
        const note = this.state.reason.trim();
        this.dnwSent = { dnw_reason_id: reason.id, dnw_reason_name: reason.name, dnw_note: note };
        // Odoo reads the text and builds the payload before its first await. It
        // gets "Reason: note" for the receipt, then the window gets the note back.
        this.state.reason = note ? `${reason.name}: ${note}` : reason.name;
        const done = super.confirm(...arguments);
        this.state.reason = note;
        this.dnwSent = null;
        return done;
    },

    _prepareTryCashInOutPayload() {
        const result = super._prepareTryCashInOutPayload(...arguments);
        if (this.dnwSent) {
            result[result.length - 1] = { ...result[result.length - 1], ...this.dnwSent };
        }
        return result;
    },
});
