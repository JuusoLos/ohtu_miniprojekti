*** Settings ***
Library    Browser
Resource    resource.robot
Test Setup    Reset Database
Suite Setup    Open And Configure Browser
Suite Teardown    Close Browser

*** Test Cases ***
BibTeXin voi luoda, kopioida leikepöydälle ja ladata
    Create Article    BibtexArticle
    Create Book    BibtexBook
    Create Conference Article    BibtexConference

    Go To    ${HOME_URL}
    Click    css=.source-card:nth-child(1) input.source-card-checkbox
    Click    css=.source-card:nth-child(2) input.source-card-checkbox
    Click    css=#generate-bibtex-button

    Grant Permissions    clipboard-read    clipboard-write
    Click    css=#copy-bibtex-button
    Get Text    css=#copy-bibtex-button    ==    Kopioitu!

    ${download_promise}=    Promise To Wait For Download
    Click    css=.bibtex-actions form button
    ${download}=    Wait For    ${download_promise}
    Should Be Equal    ${download}[suggestedFilename]    citations.bib
    Should Be Equal    ${download}[state]    finished