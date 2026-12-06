*** Settings ***
Resource    resource.robot
Test Setup    Reset Database
Suite Setup    Open And Configure Browser
Suite Teardown    Close Browser

*** Test Cases ***
Hakukentta on etusivulla
    Go To    ${HOME_URL}
    Get Element    css=#citation-search-input
    Get Element    css=#citation-search-button

Haku suodattaa lahteet otsikon perusteella
    Create Article
    Create Book
    Go To    ${HOME_URL}
    Fill Text    css=#citation-search-input    Testikirja
    Click    css=#citation-search-button
    ${count}=    Get Element Count    css=.source-card
    Should Be Equal As Integers    ${count}    1
    Get Text    css=.source-card-link    ==    Testikirja
    Get Text    css=.search-summary    *=    Hakutuloksia: 1

Haku loytaa myos muut lahdetiedot
    Create Article
    Create Book
    Go To    ${HOME_URL}
    Fill Text    css=#citation-search-input    Testijulkaisija
    Click    css=#citation-search-button
    ${count}=    Get Element Count    css=.source-card
    Should Be Equal As Integers    ${count}    1
    Get Text    css=.source-card-link    ==    Testikirja

Haku ei riipu kirjainkoosta
    Create Article
    Create Book
    Go To    ${HOME_URL}
    Fill Text    css=#citation-search-input    tEsTiKiRjA
    Click    css=#citation-search-button
    ${count}=    Get Element Count    css=.source-card
    Should Be Equal As Integers    ${count}    1
    Get Text    css=.source-card-link    ==    Testikirja

Tuntematon hakutermi nayttaa ilmoituksen
    Create Article
    Go To    ${HOME_URL}
    Fill Text    css=#citation-search-input    mahdoton-hakutermi
    Click    css=#citation-search-button
    Get Text    css=body    *=    Hakua vastaavia lähteitä ei löytynyt.
    ${count}=    Get Element Count    css=.source-card
    Should Be Equal As Integers    ${count}    0

Haun tyhjentaminen palauttaa kaikki lahteet
    Create Article
    Create Book
    Go To    ${HOME_URL}
    Fill Text    css=#citation-search-input    Testikirja
    Click    css=#citation-search-button
    Get Attribute    css=#citation-search-input    value    ==    Testikirja
    Click    css=.search-clear-button
    ${count}=    Get Element Count    css=.source-card
    Should Be Equal As Integers    ${count}    2
