"""
Corporate Debt Waterfall Model
Matteo Paganini
Just for fun

This is my corporate debt waterfall model which is a recreation of a FMWC 2021 Question. I first followed a
hard case in excel and now am reproducing it in python using the same inputs.  This model uses two debt tranches 
(senior debt is senior to subordinate debt) and returns if(yes/no) the comapny defaults on its debt. Any missed payment
in this model causes a default (there are no partial payment terms). The model uses fixed CFADS to 
pay off both tranches: Senior debt is payed as a spread to LIBOR at +400bps (floating rate debt) and the Subordinate debt has a fixed
interest rate. Both tranches assume an agreed upon repayment schedule for the principal (no lump sum). The parameters which
will become variables in the Monte Carlo version (CFADS, LIBOR ) are fixed in this model. Model spans over 15 year period.

What is NOT implemented in this model (which IS implemented in excel):
1) No CFADS volatility -- this will be implemented in the Monte Carlo version
2) Senior Debt is floating, but its unchanging - this will become a variable in the Monte Carlo
3) Subbordinate Debt is a simple fixed rate (the excel has a discount on FY1 interest rates for SUB)
4) No Revolving Line of Credit
5) No accelerated repayayment -- only interest and amort repay are reflected
6) Monte Carlo simulator will be completed in a seperate file

Next Step: How do I make Senior tranche floating?

"""

class DebtTranche:
    """
    Represents both tranches of debt. [Return here when Senior tranche is floating]
    """
    
    def __init__(self, name, initial_balance, libor, spread, term_years, seniority):
        self.name = name
        self.initial_balance = initial_balance #the opening balance
        self.balance = initial_balance #variable for changing balance after payments
        self.libor = libor #LIBOR
        self.spread = spread
        self.term_years = term_years #loan term length
        self.seniority = seniority
        self.defaulted = False
        self.defaulted_on = None
        
    def accrue_interest(self):
        """
        Interest due for the period.
        """
        return self.balance * (self.libor + self.spread)

    
    def amort_payment(self):
        """
        Mandatory payment by term (of the senior debt tranche in this case). Fixed amortization payment by year. NO DSCR yet.
        """
        return min(self.initial_balance / self.term_years, self.balance)
    
    def pay(self, cash_available):
        """
        Applies cash to interest first then amortization payment. Returns remaining cash.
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
    
    def __init__(self, CFADS, debts):
        self.CFADS = CFADS
        self.debts = sorted(debts, key=lambda d: d.seniority)
        self.equity_cf = 0
        self.cash_balance = 0
        self.defaulted = False
        
    def waterfall(self):      
        cash = self.CFADS
        for tranche in self.debts:
            cash, defaulted = tranche.pay(cash)
            if defaulted:
                self.defaulted = True
                self.defaulted_on = tranche.name
                print("Company has defaulted on", tranche.name)
                return 0, 0

        #For equity cash flows while the debt balance remains, the model assumes 60% of the remaining balance (after interest and amort
        #are payed) goes to equity shareholders, and the rest stays in the company
        to_equity = cash * 0.6
        retained = cash - to_equity
        self.equity_cf += to_equity
        self.cash_balance += retained
        print("To equity investors this year: ", to_equity, " $k")
        print("Retained earnings: ", retained)
        print("Remaining on Senior Debt:", self.debts[0].balance)
        print("Remaining on Subordinate Debt: ", self.debts[1].balance)
        return to_equity, retained

    def run(self, years):
        for year in range(1, years+1):
            to_equity, retained = self.waterfall()
            if self.defaulted:
                print("Year " + str(year) + ": DEFAULT on " + self.defaulted_on)
                return year
        print("Year " + str(year) + ": equity " + format(to_equity, ",.0f")
              + " | retained " + format(retained, ",.0f")
              + " | senior bal " + format(self.debts[0].balance, ",.0f")
              + " | sub bal " + format(self.debts[1].balance, ",.0f")
              + " | cash bal " + format(self.cash_balance, ",.0f"))
        print("No default over " + str(years) + " years")
        return None

def main():
    """
    Gives parameters for the model. Dollar values are represented in $k.
    """
    running = True
    
    while running:
        senior_debt = DebtTranche(
        name="Senior Debt",
        initial_balance=250000, 
        libor=0.035, 
        spread=0.04,
        term_years=15,
        seniority=1)

        sub_debt = DebtTranche(
        name="Subordinate Debt",
        initial_balance=70000,
        libor=0.0,   #because sub isn't a floater
        spread=0.12, #substituting the int rate as spread parameter
        term_years=15,
        seniority=2)

        company = Company(CFADS=50000,debts=[senior_debt, sub_debt])

        print("Beginning senior loan balance: ", senior_debt.initial_balance, " $k")
        print("Beginning subordinate loan balance: ", sub_debt.initial_balance, " $k")
        company.run(15)
        running = False
        
if __name__ == "__main__":
    main()



