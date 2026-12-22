# SAS products DS pipeline project

An end-to-end pipeline. From scraping the data, cleaning it and running through a model.

# Project description
The goal is to predict the category of product based on its nutrition facts.

# 1.Data description
The data was entirely scraped by me from SAS supermarket website https://www.sas.am/en/ and kept in .csv file(exclusive dataset) mainly using *requests* and *BeautifulSoup* libraries. Also *playwrigth* was used for buttong pressing and *asyncio* with *aiohttp* for sending new requests while still waiting for the old one to response because every product is a request on its own(pseudo parallelism).

Raw data consists of a little over 2600 pieces of product, consisting of [Category name, Subcategory name, Product name, Product price, Brand, kcal, Proteins, Fats, Carbohydrates].

Example:
"Cookies, waffles",Cookies,"Chocolate cookies ""Bahlsen Coffee Time"" 155g",1430,Bahlsen,494.0,6.8,22.0,68.0

# 2.Data preprocessing
Not every product had full information about it. Only a little over 800 pieces of data had every nutrition fact (~250 with two facts and ~100 with 1).

I decided not to do data imputation, due to high possibility of erroneous predicions(my opinion).

So, only full data was used for the model.

# 3.Model
I decided to go with a simple knn for classification. I thought model that needs to learn wouldn't perform better than knn(if not much worse, but it's a theory, might check later) due to small data.

Model accuracy:

                    precision    recall    f1-score

    accuracy                                   0.47

    macro avg            0.53      0.49        0.48

    weighted avg         0.53      0.47        0.47

(performs almost like random model)


Consfusion matrix:

<img width="530" height="472" alt="image" src="https://github.com/user-attachments/assets/5c0f7b2f-e289-4f0b-9566-599650ef0aa2" />



It's not much, but it's honest work).
