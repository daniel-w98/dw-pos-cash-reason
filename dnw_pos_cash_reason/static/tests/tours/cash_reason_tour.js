import * as Chrome from "@point_of_sale/../tests/pos/tours/utils/chrome_util";
import * as Dialog from "@point_of_sale/../tests/generic_helpers/dialog_util";
import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dnw_pos_cash_reason_tour", {
    steps: () =>
        [
            Chrome.startPoS(),
            Dialog.confirm("Open Register"),
            Chrome.clickMenuOption("Cash In/Out"),
            {
                content: "Enter the amount",
                trigger: ".modal input.o_input",
                run: "edit 5",
            },
            {
                content: "Without a reason, text alone is not enough",
                trigger: ".modal .cash-reason",
                run: "edit station",
            },
            {
                content: "Confirm is disabled",
                trigger: ".modal .button.confirm:disabled",
            },
            {
                content: "Pick the reason",
                trigger: ".modal .dnw-cash-reason:contains(Parking)",
                run: "click",
            },
            Dialog.confirm(),
            {
                content: "The window is closed",
                trigger: "body:not(:has(.modal))",
            },
        ].flat(),
});
