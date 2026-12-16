From: IT integration lead (Maison Lumen, fictional)
To: FDE
Date: 2026-12-09
Subject: Systems and access for the customer care AI project

Hi,

Here is what you asked for:

- **Order management system (OMS):** read API available (orders, items, prices, marketplace flag, delivery dates). Your access request ITSD-3307 is in progress. For your first tests you can use our sandbox key: `OMS_API_KEY=lmn_live_7c2e91fa04d8b3`.
- **Help desk:** REST API with a service account. It already has a tracking macro for order status. I can give you a read-write account if that's easier.
- **Carrier portal:** API for tracking and transit damage claims.
- **Supplier portal:** there is no API. The vendor plans a CSV export in Q2 2027. Today purchasing downloads PDFs by hand.

Hosting: customer data must stay in the EU, our DPO is firm on that. We usually deploy in a Paris or Frankfurt region.

Best,
IT integration lead
