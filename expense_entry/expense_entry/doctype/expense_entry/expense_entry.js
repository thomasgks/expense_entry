// Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt
frappe.provide("erpnext.accounts");

/*cur_frm.cscript.refresh= function(cur_frm,dt,dn) {
   
    //cur_frm.trigger("toggle_fields");
    msgprint('Menu loading...');
		if(cur_frm.doc.docstatus === 1) {
			cur_frm.add_custom_button(__('Accounting Ledger1'), function() {
				frappe.route_options = {
					voucher_no: cur_frm.doc.name,
					company: cur_frm.doc.company,
					group_by_voucher: false
				};
				frappe.set_route("query-report", "General Ledger");
			}, __("View"));
  
  
			cur_frm.add_custom_button(__('Payment Request'), function() {
							//me.make_payment_request();
						}, __('Create'));
			cur_frm.page.set_inner_btn_group_as_primary(__('Create'));
		
 	 }
 };
*/

cur_frm.cscriptvalidate = function(doc) {
	cur_frm.cscript.calculate_total(doc);
};

cur_frm.cscriptcalculate_total = function(doc){
	doc.total_claimed_amount = 0;
	doc.total_sanctioned_amount = 0;
	$.each((doc.expenses || []), function(i, d) {
		doc.total_payable_amount += flt(d.amount);
	});

	refresh_field("doc.total_payable_amount ");
};

cur_frm.cscriptcalculate_total_amount = function(doc,cdt,cdn){
	cur_frm.cscript.calculate_total(doc,cdt,cdn);
};


