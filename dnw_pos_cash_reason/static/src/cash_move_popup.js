/** @odoo-module */

import { CashMovePopup } from "@point_of_sale/app/navbar/cash_move_popup/cash_move_popup";
import { PosStore } from "@point_of_sale/app/store/pos_store";
import { _t } from "@web/core/l10n/translation";
import { roundDecimals } from "@web/core/utils/numbers";
import { patch } from "@web/core/utils/patch";
import { parseFloat } from "@web/views/fields/parsers";

patch(PosStore.prototype, {
    async _processData(loadedData) {
        await super._processData(...arguments);
        this.dnwCashReasons = loadedData["dnw.pos.cash.reason"];
    },
});

patch(CashMovePopup.prototype, {
    setup() {
        super.setup(...arguments);
        this.state.dnwReasonId = false;
        // confirm() builds the values for the server inside its own code, so
        // the reason is added to them where this window calls the server.
        const orm = this.orm;
        this.orm = {
            call: (model, method, args, kwargs) => {
                if (method === "try_cash_in_out" && this.dnwSent) {
                    args[4] = { ...args[4], ...this.dnwSent };
                }
                return orm.call(model, method, args, kwargs);
            },
        };
    },

    /** The reasons that fit the chosen direction. None: the window works as in standard Odoo. */
    get dnwReasons() {
        return (this.pos.dnwCashReasons || [])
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

    /** Tell if Confirm may be pressed. */
    dnwIsValidCashMove() {
        if (!this.env.utils.isValidFloat(this.state.amount)) {
            return false;
        }
        const reason = this.dnwReason;
        if (reason) {
            const decimals = this.pos.currency.decimal_places;
            return (
                roundDecimals(parseFloat(this.state.amount) || 0, decimals) > 0 &&
                (!reason.note_required || this.state.reason.trim() !== "")
            );
        }
        return !this.dnwReasons.length || this.pos.config.dnw_allow_free_reason;
    },

    async confirm() {
        // The Enter key calls this too, so check again here.
        if (this.dnwReasons.length && !this.dnwIsValidCashMove()) {
            return;
        }
        const reason = this.dnwReason;
        if (!reason) {
            return super.confirm(...arguments);
        }
        const note = this.state.reason.trim();
        this.dnwSent = { dnw_reason_id: reason.id, dnw_reason_name: reason.name, dnw_note: note };
        // Odoo reads the text and calls the server before its first await. It
        // gets "Reason: note" for the receipt, then the window gets the note back.
        this.state.reason = note ? `${reason.name}: ${note}` : reason.name;
        const done = super.confirm(...arguments);
        this.state.reason = note;
        this.dnwSent = null;
        return done;
    },
});
