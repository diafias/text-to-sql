TECHNICAL SPECIFICATION
Digital Goods
Transaction
Inquiry
Description
This API is used to check user data before payment. Data from
partner will validate before API send request to biller. This API not
mandatory depends on product if product is prepaid (Not include PLNPRE
or E-Wallet open) then partner not need to send inquiry to aggregator.
Database (146 MULTIBILLER).
Sequence Diagram
Payment Sync
Description
This API is used to make transactions. Partner will receive a
response after all processing is complete. This API has optional validation
for checking if products have inquiry or not and check the database for
match data inquiry and payment.
Sequence Diagram.
Payment Async
Description
This API is used to make transactions. Partner will receive a
response after API validation completes. This API has optional validation
for checking if products have inquiry or not and check the database for
match data inquiry and payment.
Sequence Diagram
Advice
Description
This API is used to check if a payment is successful, in which case
the customer receives a payment reference number(receiptcode). The
data source comes from 146(MULTIBILLER), schema ppobprod in tables
tb_m_logpaydata, tb_r_logsuspectdata, tb_r_logpayrefund.
Partner requests advice by sending transaction data (tracking_ref,
partner_id, customer_id, product_id) to PPOB service.
In the PPOB service at the advice end-point, check the transaction data
sent by the partner in the ppob.tb_r_logpaydata, ppob.tb_r_logpayrefund,
or ppob.tb_r_logsuspectdata tables.
After checking the transaction data, there are data exists and not exists
conditions:
● If the data exists and the response status on the transaction data is
successful, then the data return to the partner is successful.
● If the data exists and the response status on the transaction data is
failed, then the data return to the partner is failed.
● If the data does not exist, then proceed to the next point, namely
point 4
Check in productId in table ppob.tb_m_biller_ppob to get supplierId.
Master data for supplierId can be seen in table ppob.tb_m_supplier
After getting the supplierId, the system will send data to the external
supplier service according to the supplierId.
Sequence Diagram
Notify
Description
This API is used to send transaction status.
Sequence Diagram
Post – Transaction
Description
This API is used to add or enter a list of suspect transactions that
have received actual status from the biller. Data will be inserted in
(MULTIBILLER), ppobprod schema in the tb_r_logsuspectdata_temp
table.
table tb_r_logsuspectdata_temp consists of columns tracking_ref,
customer_id, product_id, supplier_name, amount, initial_status which is
the initial status of the transaction contained in table tb_r_logsuspectdata,
actual_status which is the status obtained by the data team from the
transaction report on D + 1 from the biller, is_updated for the transaction
marker column has been updated or not, final_status which is the final
status of the transaction after being updated, receipt_no for successful
transactions, and supplier_ref.
The data engineer team will use this API to insert data into the
tb_r_logsuspectdata_temp table for suspect data transactions from the
report results on d+1 to get the final status of the biller.
Sequence Diagram
Put – Update Transaction
Description
This API is used to change the final status to a successful
transaction. The data source comes from 146(MULTIBILLER), schema
ppobprod in tb_r_logsuspectdata_temp, tb_r_logpaydata.
This API will be executed if the "actual_status" of the inserted
transaction is SUCCESS, then the Put - Update Transaction API will run
and update the data to SUCCESS in "final_status" then the suspect
transaction data that was originally contained in the tb_r_logsuspectdata
table will move to the tb_r_logpaydata table to become successful
transaction data.
Sequence Diagram
Put – Transaction Notify
Description
This API is used to change final transaction status with send notify
to partner. List transaction only transaction with failed status. This API
using trackingreff, customerid , partnerid and productid to access
tb_m_logpaysuspect then use data from logpaysuspect for build response
payment to send to partner.
Sequence Diagram
Product Management
Get Category
Description
This API is used to get all category lists with its detail. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Get Products
Description
This API is used to get all product list based on the requested
product type. The data source comes from 146(MULTIBILLER), schema
ppobprod in tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Request Product Management
Description
This API is used to send a request to update product data by
sending a file containing the product data to be updated. The data source
comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Get Product Management
Description
This API is used to get all product management lists. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Get Product Export Management
Description
This API is used to get product data that will be in the template file.
The data source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Get Product Detail
Description
This API is used to get product detail based on the requested
product type. The data source comes from 146(MULTIBILLER), schema
ppobprod in tb_m_category_layer, tb_m_provider, tb_m_supplier_inventory,
tb_m_sellingprice, tb_m_switchppobv2, tb_m_biller_pbob,
tb_m_supplier_ppob_product.
Sequence Diagram
Supplier Fee/Fee Management
Request Supplier Fee
Description
This API is used to send a request to update supplier fee data by
sending a file containing the supplier fee data to be updated. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_provider, tb_m_supplier_inventory, tb_m_sellingprice,
tb_m_switchppobv2, tb_m_biller_pbob, tb_m_supplier_ppob_product,
tb_m_supplier, tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Get Supplier Fee
Description
This API is used to get a list of product billerfee data. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_provider, tb_m_supplier_inventory, tb_m_sellingprice,
tb_m_switchppobv2, tb_m_biller_pbob, tb_m_supplier_ppob_product,
tb_m_supplier, tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Export Supplier Fee
Description
This API is used to get supplier fee data that will be in the template
file. The data source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_provider, tb_m_supplier_inventory, tb_m_sellingprice,
tb_m_switchppobv2, tb_m_biller_pbob, tb_m_supplier_ppob_product,
tb_m_supplier, tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Update Supplier Fee
Description
This API is used to update supplier fee data. The data source comes
from 146(MULTIBILLER), schema ppobprod in tb_m_provider,
tb_m_supplier_inventory, tb_m_sellingprice, tb_m_switchppobv2,
tb_m_biller_pbob, tb_m_supplier_ppob_product, tb_m_supplier,
tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Switching Supplier
Description
This API is used to switch product suppliers to other suppliers. The
data source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_provider, tb_m_supplier_inventory, tb_m_sellingprice,
tb_m_switchppobv2, tb_m_biller_pbob, tb_m_supplier_ppob_product,
tb_m_supplier, tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Switch List
Description
This API is used to get a list of product data and its supplier. The
data source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_provider, tb_m_supplier_inventory, tb_m_sellingprice,
tb_m_switchppobv2, tb_m_biller_pbob, tb_m_supplier_ppob_product,
tb_m_supplier, tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Get Supplier List
Description
This API is used to get a list of supplier data. The data source
comes from 146(MULTIBILLER), schema ppobprod in tb_m_provider,
tb_m_supplier_inventory, tb_m_sellingprice, tb_m_switchppobv2,
tb_m_biller_pbob, tb_m_supplier_ppob_product, tb_m_supplier,
tb_m_supplier_detail, tb_m_header_supplier_ppob,
tb_m_supplier_ppob_temp.
Sequence Diagram
Provider Management
Request Provider Management
Description
This API is used to send a request to update provider data by
sending a file containing the provider data to be updated. The data source
comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_provider_temp,
tb_m_agentppobv2.
Sequence Diagram
Get Provider List
Description
This API is used to get provider list data. The data source comes
from 146(MULTIBILLER), schema ppobprod in tb_m_category_layer,
tb_m_provider, tb_m_provider_temp, tb_m_agentppobv2.
Sequence Diagram
Get Provider Detail
Description
This API is used to get detailed provider list data. The data source
comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_provider_temp,
tb_m_agentppobv2.
Sequence Diagram
Export Provider Management
Description
This API is used to get provider data that will be in the template
file. The data source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_category_layer, tb_m_provider, tb_m_provider_temp,
tb_m_agentppobv2.
Sequence Diagram
Approval Management
Get Approval List
Description
This API is used to get list of request approval data. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_header_supplier_ppob, tb_m_supplier_ppob_temp,
tb_m_agentppobv2.
Sequence Diagram
Get Request Approval Detail List
Description
This API is used to get request approval detail data. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_header_supplier_ppob, tb_m_supplier_ppob_temp,
tb_m_agentppobv2.
Sequence Diagram
Get Approval Download
Description
This API is used to download request approval data. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_header_supplier_ppob, tb_m_supplier_ppob_temp,
tb_m_agentppobv2.
Sequence Diagram
E-Money
Info E-Money
Description
This API is used to get info emoney. When the biller sends a
success response. database 146(MULTIBILLER), schema ppobprod insert
data to table tb_r_inquiry and tb_r_paymentgamepulsa.
Sequence Diagram
Update E-Money
Description
This API is used to update amount emoney. When the biller sends a
success response. database 146(MULTIBILLER), schema ppobprod insert
tb_r_logpaydata and update data tb_r_paymentgamepulsa. When the biller
dont send a successful response. insert tb_r_logsuspectdata
Sequence Diagram
Check Balance
Check Supplier Balance
Description
This API is used to check the balance of every supplier. The data
source comes from 146(MULTIBILLER), schema ppobprod in
tb_m_supplier_balance and tb_m_supplier_partner_config.
Sequence Diagram
Update Supplier Balance
Description
This API is used to update the balance of every supplier. database
(MULTIBILLER), schema ppobprod update tb_m_supplier.
Sequence Diagram
Callback
Supply Callback
Description
This API is used for the supply team to send callbacks received
from biller/supplier to be forwarded to partners.
Sequence Diagram
