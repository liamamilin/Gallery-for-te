import csv
def main() -> None:
    sample = "a;b\n1;2\n"
    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    print(dialect.delimiter); assert dialect.delimiter == ";"; print("PASS")
if __name__ == "__main__": main()
