*** Settings ***
Resource    resource.robot
Test Setup    Reset Database
Suite Setup    Open And Configure Browser
Suite Teardown    Close Browser

*** Test Cases ***
Käyttäjä pääsee kategoriasivulle
    Create Article With Category    e2e-kategoria
    Go To    ${HOME_URL}
    Click    css=a[href="/categories"]

    ${url}=    Get Url
    Should End With    ${url}    /categories
    Get Text    css=h1    ==    Kategoriat

Tyhjä kategoriasivu näyttää ilmoituksen
    Go To    ${HOME_URL}/categories

    ${page_text}=    Get Text    body
    Should Contain    ${page_text}    Ei kategorioita saatavilla.

Kategoriasivulta voi poistaa lähteen
    Create Article With Category    poistettava
    Go To    ${HOME_URL}/categories
    Click    css=.category-accordion summary
    Click    css=.category-accordion input.source-card-checkbox
    Handle Future Dialogs    action=accept
    Click    css=#delete-citations-button

    ${page_text}=    Get Text    body
    Should Contain    ${page_text}    Ei lisättyjä lähteitä.

Kategoriasivulta voi avata BibTeX-toiminnon
    Create Article With Category    bibtex-kategoria
    Go To    ${HOME_URL}/categories
    Click    css=.category-accordion summary
    Click    css=.category-accordion input.source-card-checkbox
    Click    css=#generate-bibtex-button

    Get Text    css=h1    ==    BibTeX

Viite jossa on useita kategorioita näkyy jokaisen kategorian alla
    Create Article With Categories    ensimmäinen    toinen
    Go To    ${HOME_URL}/categories

    ${category_count}=    Get Element Count    css=.category-accordion
    Should Be Equal As Integers    ${category_count}    2
    Click    css=.category-accordion:nth-of-type(1) summary
    Click    css=.category-accordion:nth-of-type(2) summary
    ${first_category_citation}=    Get Text    css=.category-accordion:nth-of-type(1) .source-card-link
    ${second_category_citation}=    Get Text    css=.category-accordion:nth-of-type(2) .source-card-link
    Should Be Equal    ${first_category_citation}    Testiartikkeli
    Should Be Equal    ${second_category_citation}    Testiartikkeli