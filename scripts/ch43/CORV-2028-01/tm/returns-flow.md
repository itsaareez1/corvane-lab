# Returns: how the data flows (Priya Nandakumar, 4 February 2028)

Live since 15 November 2027. Built in six weeks with Halvring
Returns, before the peak season.

1. A customer of Corvane signs in to the **portal** and opens a
   return for one of its shipments (E1).
2. The portal makes a label and puts it into **label storage** in
   the cloud; a small function does the writing (E2).
3. Halvring's system asks the **returns gateway** for the return's
   details; the gateway is a new route in front of the Partner API
   (E3).
4. The consumer gets a **mail** with a link to the label, sent in
   Corvane's name from returns.corvane.example by Halvring (E5).
5. At the returns desk in Warehouse 1 a **label kiosk** from
   Halvring prints labels for parcels that arrive without one. It
   talks to the label service (E4).
6. Staff at the desk can reprint a pallet's labels with a **script
   on jump01** (E6).
7. A **service account**, svc-returns, runs the portal's part in
   the directory (E7).
