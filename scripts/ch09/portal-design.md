# Customer portal: design note (v1.0)

**Author:** Priya Nandakumar, Lead Developer
**For:** the threat-modeling session with your firm, January 2027
**Status:** describes the portal as it runs in production today

## What the portal does

Customers' staff log in to track shipments, download invoices and
manage their own company's users. Corvane staff log in to an admin
area to help customers. Address: `https://portal.corvane.example`
(203.0.113.10).

## Who uses it

| Role | How they log in | What they can do |
|---|---|---|
| Customer user | Email and password; optional authenticator-app code (TOTP) | See their company's shipments and invoices |
| Customer admin | Same as customer user | Also add and remove users in their own company |
| Corvane support staff | Microsoft Entra ID single sign-on (OpenID Connect), with Entra's MFA | Admin area `/admin`: look up any customer, reset a customer's MFA |

About 2,300 customer users at 410 customer companies. Each company
is identified by a numeric `customer_id`.

## Components (all in Corvane's AWS account, eu-west-1)

| Component | What it is |
|---|---|
| Load balancer | AWS Application Load Balancer with AWS WAF (AWS managed rule sets). Terminates TLS. Public subnet. |
| `portal-app` | Python 3.13, Flask. Serves the single-page app (JavaScript) and its JSON API under `/api/`. Two containers on Amazon ECS (Fargate), private subnet. Listens on HTTP port 8080. |
| `invoice-worker` | Python. Every night at 02:00 UTC it renders new invoices as PDFs and uploads them to S3. ECS scheduled task, private subnet. |
| `wms-sync` | Python. Every 15 minutes it reads shipment status from the warehouse management system (WMS) in Port Halden, over the site-to-site VPN, and writes it to the portal database. ECS scheduled task, private subnet. |
| Portal database | Amazon RDS for MariaDB 11.4. Tables: `users`, `customers`, `shipments`, `invoices`, `sessions`, `password_resets`. Data subnet. |
| Invoice bucket | Amazon S3 bucket `corvane-portal-invoices`. Block Public Access is on. |
| Logs | Amazon CloudWatch Logs, 30 days. |

## How data moves

1. Browsers reach the load balancer over HTTPS (TLS 1.2 and 1.3).
2. The load balancer forwards to `portal-app` over plain HTTP on
   port 8080, inside the VPC.
3. `portal-app` connects to the database on port 3306 as the
   `portal` user. TLS is available but not required.
4. Passwords are stored as bcrypt hashes (cost 12). Sessions are a
   random ID in a cookie (`HttpOnly`, `Secure`, `SameSite=Lax`),
   with session data in the `sessions` table. Sessions last 12 hours.
5. Invoices: `GET /api/invoices/<invoice_id>/pdf` checks the user
   may see the invoice, then redirects the browser to a pre-signed
   S3 URL. Pre-signed URLs are valid for 7 days, so links in emails
   keep working.
6. Password reset: the user enters an email address; `portal-app`
   stores a token in `password_resets` and sends a link with the
   token through Amazon SES. Tokens are valid for 24 hours.
7. Staff sign-in: the browser is sent to Microsoft Entra ID, which
   returns an ID token to `/admin/callback`. `portal-app` checks the
   token's signature, issuer and audience, and that the user is in
   the Entra group `Portal-Support`.
8. The Partner API (`api.corvane.example`, a separate service run
   by the same team on Amazon EKS) writes carriers' shipment status
   updates into the same `shipments` table, using its own database
   user, `partnerapi`. Carriers' status updates include a free-text
   `note` field, which the portal shows to customers.
9. `wms-sync` uses a read-only WMS account, `svc-portal-sync`, and
   the database user `wmssync`.
10. All four components write logs to CloudWatch.

## Out of scope for this model

The Partner API itself (Chapter 20 of your plan), the support
assistant `assist.corvane.example`, and the WMS.
