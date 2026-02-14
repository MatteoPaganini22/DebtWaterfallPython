"""
Corporate Debt Waterfall Model
Matteo Paganini
Just for fun

This model uses only senior debt and does not yet implement any form of accelerated repay. 

"""

class DebtTranche:
    """
    One debt tranche only. This represents the debt instrument used by the company for financing purposes.
    """
    
    def __init__(self, name, initial_balance, int_rate, term_years, seniority):
        self.name = name
        self.initial_balance = initial_balance #the opening balance
        self.balance = initial_balance #variable for changing balance after payments
        self.int_rate = int_rate #NIBOR
        self.term_years = term_years #loan term length
        self.seniority = seniority
        self.defaulted = False
        
    def accrue_interest(self):
        """
        Interest due for the period.
        """
        return self.balance * self.int_rate

    
    def amort_payment(self):
        """
        Mandatory payment by term (of the senior debt tranche in this case).
        Fixed amortization payment by year. NO DSCR yet.
        """
        return self.initial_balance / self.term_years
    
    def pay(self, cash_available):
        """
        Applies cash to interest first then amortization payment.
        Does not model for accelerated repay.
        Returns remaining cash.
        """
        
        amort = self.amort_payment()
        interest = self.accrue_interest()
        total_due = amort + interest
        
        if cash_available < total_due:
            self.defaulted = True
            return 0, self.defaulted
        
        cash_after_interest = cash_available - interest

        principal_paid = min(cash_after_interest, amort)
        self.balance -= principal_paid

        remaining_cash = cash_after_interest - principal_paid

        return remaining_cash, self.defaulted


class Company:
    """
    Models company cash available as function the DebtTranch class.
    "cash" in this class is not equal to CFADS, it is a mutable copy.
    "cash" gets reduced as it trickles down the waterfall
    """
    
    def __init__(self, CFADS, debt):
        self.CFADS = CFADS
        self.debt = debt #must attribute DebtTranche to this variable when running
        self.equity_cf = []
        self.defaulted = False
        
    def waterfall(self):      
        cash = self.CFADS
        cash, defaulted = self.debt.pay(cash) #runs defaulted through pay to check

        if defaulted:
            self.defaulted = True
            print("Company has defaulted:", self.defaulted)
            return 0

        self.equity_cf.append(cash)
        return cash

class Revolver:
    pass

class Simulation:
    pass

def main():
    """
    Gives parameters for DebtTranche and Company.
    Assume for any value: x * 10^3
    """
    running = True
    
    while running:
        senior_debt = DebtTranche(
        name="Senior Loan",
        initial_balance=250.0,
        int_rate=0.04, #3
        term_years=15,
        seniority=1)

        company = Company(
            CFADS=30,
            debt=senior_debt)

        print("Beginning debt balance:", senior_debt.initial_balance)      
        remaining_cash = company.waterfall()
        print("Remaining cash:", remaining_cash)
        print("Ending debt balance:", senior_debt.balance)
        running = False
        
if __name__ == "__main__":
    main()



