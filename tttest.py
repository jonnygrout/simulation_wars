

#z = float(input("What is the minimum number of each group thing? "))
for z in [5, 10, 50, 150, 300, 600, 1000, 2000, 5000, 10000]:
    x = 4.4999*z**0.419826
    sum_line_number = round(1.99193*x**0.522408)
    ratio = sum_line_number/x
    print(f"{z}: {sum_line_number}")