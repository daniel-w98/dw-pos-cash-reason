/** @odoo-module */

import * as Chrome from "@point_of_sale/../tests/tours/helpers/ChromeTourMethods";
import * as ProductScreen from "@point_of_sale/../tests/tours/helpers/ProductScreenTourMethods";
import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dnw_pos_cash_reason_tour", {
    test: true,
    url: "/pos/ui",
    steps: () =>
        [
            ProductScreen.confirmOpeningPopup(),
            Chrome.clickMenuButton(),
            {
                content: "Open the Cash In/Out window",
                trigger: ".menu-item:contains(Cash In/Out)",
            },
            {
                content: "Enter the amount",
                trigger: ".cash-move-popup .input-amount input",
                run: "text 5",
            },
            {
                content: "Without a reason, text alone is not enough",
                trigger: ".cash-move-popup #reason",
                run: "text station",
            },
            {
                content: "Confirm is disabled",
                trigger: ".cash-move-popup .button.confirm:disabled",
                isCheck: true,
            },
            {
                content: "Pick the reason",
                trigger: ".cash-move-popup .dnw-cash-reason:contains(Parking)",
            },
            {
                content: "Confirm",
                trigger: ".cash-move-popup .button.confirm:not(:disabled)",
            },
            {
                content: "The window is closed",
                trigger: "body:not(:has(.cash-move-popup))",
                isCheck: true,
            },
        ].flat(),
});
