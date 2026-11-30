*** Settings ***
Resource    resource.robot
Test Setup    Reset Database
Suite Setup    Open And Configure Browser
Suite Teardown    Close Browser

*** Test Cases ***
Yhden artikkelin arvon muokkaaminen
    Create Article
    Click    css=a[href="/"]
    Click    css=a:has-text("Testiartikkeli")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="article-title"]    Muokattu otsikko
    Click    css=button[id="article-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="article-title"]    ==    Muokattu otsikko
    Get Text    css=input[id="article-author"]    ==    Testikirjoittaja

Usean artikkelin arvon muokkaaminen
    Create Article
    Click    css=a[href="/"]
    Click    css=a:has-text("Testiartikkeli")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="article-author"]    Uusi Kirjoittaja
    Fill Text    css=input[id="article-title"]    Uusi otsikko
    Fill Text    css=input[id="article-journal"]    Uusi julkaisu
    Fill Text    css=input[id="article-year"]    2025
    Click    css=button[id="article-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="article-author"]    ==    Uusi Kirjoittaja
    Get Text    css=input[id="article-title"]    ==    Uusi otsikko
    Get Text    css=input[id="article-journal"]    ==    Uusi julkaisu
    Get Text    css=input[id="article-year"]    ==    2025

Artikkelin viiteavaimen yksilöllisyys säilyy muokattaessa
    Create Article
    ${citation_key}=    Create Article
    Click    css=a[href="/"]
    Click    a:has-text("Testiartikkeli") >> nth=0
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="article-citation_key"]    ${citation_key}
    Click    css=button[id="article-submit"]
    SLEEP    0.1s
    Get Text    body    contains    Viiteavain on jo käytössä.

Yhden kirjan arvon muokkaaminen
    Create Book
    Click    css=a[href="/"]
    Click    css=a:has-text("Testikirja")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="book-title"]    Muokattu kirja
    Click    css=button[id="book-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="book-title"]    ==    Muokattu kirja
    Get Text    css=input[id="book-publisher"]    ==    Testijulkaisija

Usean kirjan arvon muokkaaminen
    Create Book
    Click    css=a[href="/"]
    Click    css=a:has-text("Testikirja")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="book-author"]    Uusi Kirjoittaja
    Fill Text    css=input[id="book-title"]    Uusi kirja
    Fill Text    css=input[id="book-publisher"]    Uusi kustantaja
    Fill Text    css=input[id="book-year"]    2024
    Fill Text    css=input[id="book-pages"]    5-99
    Fill Text    css=input[id="book-edition"]    2
    Click    css=button[id="book-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="book-author"]    ==    Uusi Kirjoittaja
    Get Text    css=input[id="book-title"]    ==    Uusi kirja
    Get Text    css=input[id="book-publisher"]    ==    Uusi kustantaja
    Get Text    css=input[id="book-year"]    ==    2024
    Get Text    css=input[id="book-pages"]    ==    5-99
    Get Text    css=input[id="book-edition"]    ==    2

Kirjan viiteavaimen yksilöllisyys säilyy muokattaessa
    Create Book
    ${citation_key}=   Create Book
    Click    css=a[href="/"]
    Click    a:has-text("Testikirja") >> nth=0
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="book-citation_key"]    ${citation_key}
    Click    css=button[id="book-submit"]
    SLEEP    0.1s
    Get Text    body    contains    Viiteavain on jo käytössä.

Yhden konferenssi julkaisun arvon muokkaaminen
    Create Conference Article
    Click    css=a[href="/"]
    Click    css=a:has-text("Testijulkaisu")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="conf-title"]    Muokattu konferenssi julkaisu
    Click    css=button[id="conf-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="conf-title"]    ==    Muokattu konferenssi julkaisu
    Get Text    css=input[id="conf-conference_name"]    ==    Testikonferenssi

Usean konferenssi julkaisun arvon muokkaaminen
    Create Conference Article
    Click    css=a[href="/"]
    Click    css=a:has-text("Testijulkaisu")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="conf-author"]    Uusi Kirjoittaja
    Fill Text    css=input[id="conf-title"]    Uusi otsikko
    Fill Text    css=input[id="conf-conference_name"]    Uusi konferenssi
    Fill Text    css=input[id="conf-city"]    Uusi kaupunki
    Fill Text    css=input[id="conf-year"]    2023
    Click    css=button[id="conf-submit"]
    SLEEP    0.1s
    Get Text    css=input[id="conf-author"]    ==    Uusi Kirjoittaja
    Get Text    css=input[id="conf-title"]    ==    Uusi otsikko
    Get Text    css=input[id="conf-conference_name"]    ==    Uusi konferenssi
    Get Text    css=input[id="conf-city"]    ==    Uusi kaupunki
    Get Text    css=input[id="conf-year"]    ==    2023

Konferenssi julkaisun viiteavaimen yksilöllisyys säilyy muokattaessa
    Create Conference Article
    ${citation_key}=    Create Conference Article
    Click    css=a[href="/"]
    Click    css=a:has-text("Testijulkaisu") >> nth=0
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Fill Text    css=input[id="conf-citation_key"]    ${citation_key}
    SLEEP    0.1s
    Click    css=button[id="conf-submit"]
    Get Text    body    contains    Viiteavain on jo käytössä.
