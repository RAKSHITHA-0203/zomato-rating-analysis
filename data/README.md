# Dataset instructions

No restaurant data is included in this repository. The analysis does not download,
scrape, or fabricate restaurant records.

## Suggested source

The project is designed to work with the public Kaggle dataset
[Zomato Bangalore Restaurants](https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants)
by Himanshu Poddar. Kaggle's dataset page describes Bengaluru restaurant data
available through 15 March 2019. Download access may require a Kaggle account.

The Kaggle page identifies the data files as © the original authors and states
that the underlying data is owned by Zomato Media Pvt. Ltd.; it does not provide
a permissive dataset license. Review Kaggle's current terms and the rights
holder's terms before downloading or using the data. Use it only where you have
permission, and do not redistribute the CSV in this project or publish it to
GitHub.

## Local setup

1. Download an authorized copy of the Bengaluru restaurant CSV from the source.
2. Place the CSV in this directory as `zomato.csv` (or provide another path with
   `python main.py --input "path\to\file.csv"`).
3. Keep raw data out of version control; CSV and archive files in this directory
   are ignored by `.gitignore`.

The scripts normalize known variations in column names, then use columns that
are actually present. At minimum, the dataset must contain a usable rating
column (`rate` or `rating`) for rating analysis. See the project README for
which analyses are conditional on optional fields.
