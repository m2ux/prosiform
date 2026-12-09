---
prosiform: {}
---
# Order

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it, and a decision names the document stating which of its edges applies.

```mermaid
flowchart TD
    Entry(( )) --> Submit
    Submit --> Screen
    Screen --> Hold
    Screen --> Price
    Hold --> Price
    Price --> Discount
    Price --> Invoice
    Discount --> Invoice
    Invoice --> Exit((( )))
    Refund --> Exit((( )))

    click Entry href "elements/entry.md"
    click Submit href "elements/submit.md"
    click Screen href "elements/screen.md"
    click Hold href "elements/hold.md"
    click Price href "elements/price.md"
    click Discount href "elements/discount.md"
    click Invoice href "elements/invoice.md"
    click Refund href "elements/refund.md"
    click Exit href "elements/exit.md"
```
