# -*- coding: utf-8 -*-
# Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
from frappe.utils import get_fullname, flt, cstr
from erpnext.accounts.general_ledger import make_gl_entries
from erpnext.accounts.doctype.journal_entry.journal_entry import get_default_bank_cash_account
from erpnext.controllers.accounts_controller import AccountsController

class ExpenseEntry(AccountsController):
 
    def validate(self):
        self.set_payable_account()
        self.validate_account_details()
        self.calculate_total_amount()
        self.set_expense_account(validate=True)
        self.calculate_total_vat_amount()
        self.calculate_grand_total()
       
   # bank or cash
    def set_payable_account(self): 
        self.bank_account=""    
        self.bank = get_default_bank_cash_account(self.company, "Bank", mode_of_payment=self.get("mode_of_payment"),
        account=self.bank_account)
        self.payable_account = self.bank.account


    def set_expense_account(self, validate=False):
        for expense in self.expenses:
           if not expense.default_account or not validate:
                expense.default_account = get_expense_claim_account(expense.expense_type, self.company)["account"]


      
    def validate_account_details(self):
        if not self.cost_center:
            frappe.throw(("Cost center is required to book an expense claim"))

        if not self.payable_account:
            frappe.throw(("Please set default payable account for the company {0}").format(getlink("Company",self.company)))

        if not self.mode_of_payment:
            frappe.throw(("Mode of payment is required to make a payment").format(self.employee))
      
    def on_submit(self):        
        self.set_payable_account()
        self.make_gl_entries()
    
    def make_gl_entries(self, cancel = False):      
        gl_entries = self.get_gl_entries()
        make_gl_entries(gl_entries, cancel)
    
    def get_gl_entries(self):
        gl_entry = []
        #self.total_payable_amount=0
        #self.calculate_total_amount()
        
        # payable entry
        if self.total_payable_amount:
            gl_entry.append(
                self.get_gl_dict({
                    "account": self.payable_account,
                    "credit": self.total_payable_amount+self.total_vat_amount,
                    "credit_in_account_currency": self.total_payable_amount+self.total_vat_amount,
                    "against": ",".join([d.default_account for d in self.expenses]),
                    "against_voucher_type": self.doctype,
                    "against_voucher": self.name
                })
            )
        

        # expense entries
        for data in self.expenses:
            gl_entry.append(
                self.get_gl_dict({
                    "account": data.default_account,
                    "debit": data.amount,
                    "debit_in_account_currency": data.amount,
                    "cost_center": self.cost_center
                })
            )
        if self.total_vat_amount:
            gl_entry.append(
                self.get_gl_dict({
                    "account": self.vat_account,
                    "debit": self.total_vat_amount,
                    "debit_in_account_currency": self.total_vat_amount,
                    "against": ",".join([d.default_account for d in self.expenses]),
                    "against_voucher_type": self.doctype,
                    "against_voucher": self.name
                })
            )                    
        return gl_entry

    def calculate_total_amount(self):
        self.total_payable_amount = 0
        for d in self.get('expenses'):
            self.total_payable_amount += flt(d.amount)

    def calculate_total_vat_amount(self):
        self.total_vat_amount = 0
        for d in self.get('expenses'):
            self.total_vat_amount += flt(d.vat_amount)

    def calculate_grand_total(self):
        self.grand_total = 0
        for d in self.get('expenses'):
            self.grand_total += flt(d.amount) +flt(d.vat_amount)


@frappe.whitelist()
def get_expense_claim_account(expense_claim_type, company):
    account = frappe.db.get_value("Expense Claim Account",
        {"parent": expense_claim_type, "company": company}, "default_account")
    if not account:
        frappe.throw(_("Please set default account in Expense Claim Type {0}")
            .format(expense_claim_type))
    
    return {
        "account": account
    }