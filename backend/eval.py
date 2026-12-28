from search import search

EXPENSE = "https://github.com/AaditiDeshmukh01/Aaditi-s-project"
DANGER = "https://github.com/pallets/itsdangerous"
SAFE = "https://github.com/pallets/markupsafe"

TESTS = {
    EXPENSE: [
        ("How does user login work?", "LoginScreen AuthContext"),
        ("How does sign-up work?", "SignUpScreen AuthContext"),
        ("How does a user reset their password?", "ForgotPassword ResetPassword AuthContext"),
        ("How is the OTP verified?", "OtpScreen AuthContext"),
        ("How is a new transaction saved?", "AddTransactionModal ExpenseContext"),
        ("How can a user edit a budget?", "EditBudgetModal ExpenseContext budgets/"),
        ("How are savings goals created?", "CreateGoalModal ExpenseContext savings-goals/"),
        ("How is money added to an account?", "AddMoneyModal ExpenseContext"),
        ("How is a new account created?", "CreateAccountModal ExpenseContext"),
        ("How is spending by category shown?", "SpendingByCategory CategoryBreakdown"),
        ("How does the income vs expenses chart get data?", "IncomeVsExpensesChart"),
        ("How is the Supabase connection checked?", "test-connection supabase-health"),
        ("How does language switching work?", "LanguageContext"),
        ("How does dark mode work?", "ThemeContext"),
        ("How does mobile navigation work?", "MobileNav"),
        ("How does the sidebar work?", "Sidebar"),
        ("How are sounds played?", "audio.ts"),
    ],
    DANGER: [
        ("How is a signature verified?", "signer.py"),
        ("How is the signing key derived?", "signer.py"),
        ("Which class uses HMAC to sign?", "signer.py"),
        ("How do expired tokens get rejected?", "timed.py"),
        ("How is a timestamp added to a signature?", "timed.py"),
        ("How is data compressed for URLs?", "url_safe.py"),
        ("How is an object serialized and signed?", "serializer.py"),
        ("What error is raised for a bad signature?", "exc.py"),
        ("How is base64 decoding done?", "encoding.py"),
        ("Where is compact JSON handled?", "_json.py"),
    ],
    SAFE: [
        ("How is text escaped?", "__init__.py _native.py"),
        ("What is the Markup class?", "__init__.py"),
        ("How does Markup format strings?", "__init__.py"),
    ],
}

total = top1 = top5 = noise = 0
for repo, tests in TESTS.items():
    for question, expected in tests:
        paths = [r["path"] for r in search(repo, question)]
        hits = [any(name in p for name in expected.split()) for p in paths]
        total += 1
        top1 += bool(hits and hits[0])
        top5 += any(hits)
        noise += any("Illustration" in p for p in paths)
        if not (hits and hits[0]):
            print("MISS" if not any(hits) else "not first", "|", question, "|", paths[:2])

print(f"Top-1: {top1}/{total}  Top-5: {top5}/{total}  Illustration appeared: {noise}")