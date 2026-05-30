from selenium import webdriver
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

def scrape():
    #Input for category and filter
    category = input("Scrape specific category (default: All, case-insensitive): ").lower().strip()

    try:
        filter_by = int(input("""Select a filter (1-8):
        1. 2 Star and above.
        2. 3 Star and above.
        3. 4 Star and above.
        4. 5 Star.
        5. 4 star and below.
        6. 3 star and below.
        7. 2 star and below.
        8. 1 star.
        9. None
        Filter By: """))
    except ValueError as e:
        print("Value of filter must be an integer between 1 to 9!")
        print("Using default value instead, will apply no filter!")
        filter_by = 9

    if filter_by not in range(1, 10):
        print("No such filter, So not applying any filter!")

    data = {
        "Name": [],
        "Price": [],
        "Rating": [],
        "Availability": []
    }

    word_to_num = {
        'One': 1,
        'Two': 2,
        'Three': 3,
        'Four': 4,
        'Five': 5
    }

    sv_file_dir = 'data/'
    sv_file_name = f'{category}-filter-{filter_by}'

    #Driver setup
    driver = webdriver.Chrome()
    url = f"https://books.toscrape.com/"
    driver.get(url)

    driver.implicitly_wait(5)

    #Moving to specified category, if specified
    if category:
        try:
            sought_category = driver.find_element(By.CSS_SELECTOR, 'ul.nav.nav-list').find_element(By.CSS_SELECTOR,
                                                                                                   f'a[href*="books/{category}"]')
            sought_category.click()
        except NoSuchElementException as e:
            print('There is no category by name: ', category, '\n', e)

    while True:

        try:
            products = driver.find_elements(By.CSS_SELECTOR, 'article.product_pod')

            #Scraping data
            for product in products:
                book_name = product.find_element(By.TAG_NAME, 'h3').find_element(By.CSS_SELECTOR, 'a').get_attribute(
                    'title')
                data['Name'].append(book_name)

                book_price = product.find_element(By.CSS_SELECTOR, 'p.price_color').text
                data['Price'].append(book_price)

                book_rating = product.find_element(By.CSS_SELECTOR, 'p.star-rating').get_attribute('class').split()[1]
                book_rating_num = word_to_num[book_rating]
                data['Rating'].append(book_rating_num)

                book_availability = product.find_element(By.CSS_SELECTOR, 'p.availability').text.strip()
                data['Availability'].append(book_availability)

        except NoSuchElementException as e:
            print(e)
        except KeyError as e:
            print(e)

        try:
            #Moving to next page
            next_btn = driver.find_element(By.CSS_SELECTOR, 'li.next').find_element(By.CSS_SELECTOR, 'a')
            next_btn.click()
        except NoSuchElementException as e:
            print("There are no more pages left to scrape!")
            break

    driver.quit()

    df = pd.DataFrame(data=data)

    if filter_by:
        #Applying specified filter
        match filter_by:
            case 1:
                df = df[df['Rating'] > 1]
            case 2:
                df = df[df['Rating'] > 2]
            case 3:
                df = df[df['Rating'] > 3]
            case 4:
                df = df[df['Rating'] == 5]
            case 5:
                df = df[df['Rating'] < 5]
            case 6:
                df = df[df['Rating'] < 4]
            case 7:
                df = df[df['Rating'] < 3]
            case 8:
                df = df[df['Rating'] == 1]
            case _:
                pass

    #Exporting scraped data
    df.to_csv(f'{sv_file_dir}/{sv_file_name}.csv', sep='\t', index=False)
    df.to_json(f'{sv_file_dir}/{sv_file_name}.json', indent=4, index=False)