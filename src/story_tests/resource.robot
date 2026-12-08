*** Settings ***
Library  Browser

*** Variables ***
${SERVER}     localhost:5001
${DELAY}      500ms
${HOME_URL}   http://${SERVER}
${RESET_URL}  http://${SERVER}/reset_db
${BROWSER}    chromium
${HEADLESS}   false

*** Keywords ***
Reset Database
    Go To    ${RESET_URL}

Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context
    New Page  about:blank

Fill Article Form
    [Arguments]    ${citation_key}=${EMPTY}

    IF    '${citation_key}' == '${EMPTY}'
        ${random}=    Evaluate    __import__('uuid').uuid4().hex[:10]
        ${citation_key}=    Set Variable    TEST${random}
    END

    Fill Text    css=input[id="article-citation_key"]    ${citation_key}
    Fill Text    css=input[id="article-author"]    Testikirjoittaja
    Fill Text    css=input[id="article-title"]    Testiartikkeli
    Fill Text    css=input[id="article-journal"]    Testijulkaisu
    Fill Text    css=input[id="article-year"]    2026

    RETURN    ${citation_key}

Fill Book Form
    [Arguments]    ${citation_key}=${EMPTY}

    IF    '${citation_key}' == '${EMPTY}'
        ${random}=    Evaluate    __import__('uuid').uuid4().hex[:10]
        ${citation_key}=    Set Variable    TEST${random}
    END

    Fill Text    css=input[id="book-citation_key"]    ${citation_key}
    Fill Text    css=input[id="book-author"]    Testikirjoittaja
    Fill Text    css=input[id="book-title"]    Testikirja
    Fill Text    css=input[id="book-publisher"]    Testijulkaisija
    Fill Text    css=input[id="book-year"]    2026
    Fill Text    css=input[id="book-pages"]    1-12
    Fill Text    css=input[id="book-edition"]    1

    RETURN    ${citation_key}

Fill Conference Article Form
    [Arguments]    ${citation_key}=${EMPTY}

    IF    '${citation_key}' == '${EMPTY}'
        ${random}=    Evaluate    __import__('uuid').uuid4().hex[:10]
        ${citation_key}=    Set Variable    TEST${random}
    END

    Fill Text     css=input[id="conf-citation_key"]    ${citation_key}
    Fill Text     css=input[id="conf-author"]    Testikirjoittaja
    Fill Text     css=input[id="conf-title"]    Testijulkaisu
    Fill Text     css=input[id="conf-conference_name"]    Testikonferenssi
    Fill Text     css=input[id="conf-city"]   Testikaupunki
    Fill Text     css=input[id="conf-year"]    2026

    RETURN    ${citation_key}

Create Article
    [Arguments]    ${citation_key}=${EMPTY}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="article-form"]
    ${citation_key}=    Fill Article Form    ${citation_key}
    Click    css=button[id="article-submit"]
    SLEEP    0.1s

    RETURN    ${citation_key}

Create Book
    [Arguments]    ${citation_key}=${EMPTY}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="book-form"]
    ${citation_key}=    Fill Book Form    ${citation_key}
    Click    css=button[id="book-submit"]
    SLEEP    0.1s

    RETURN    ${citation_key}

Create Conference Article
    [Arguments]    ${citation_key}=${EMPTY}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="conference-article-form"]
    ${citation_key}=    Fill Conference Article Form    ${citation_key}
    Click    css=button[id="conf-submit"]
    SLEEP    0.1s

    RETURN    ${citation_key}

Add Category
    [Arguments]    ${container}    ${category}
    Fill Text    css=${container} .category input[name="new"]    ${category}
    Click    css=${container} .category button.category-add
    Sleep    0.1s

Add Categories 
    [Arguments]    ${container}    @{categories}

    FOR    ${category}    IN    @{categories}
        Add Category    ${container}    ${category}
    END

Category Should Exist In Options
    [Arguments]    ${container}    ${category}
    ${count}=    Get Element Count    css=${container}.category datalist option[value="${category}"]
    Should Be Equal As Integers    ${count}    1

Citation Should Have Category
    [Arguments]    ${container}    ${category}
    Get Text    ${container} >> css=.category .chip:has-text("${category}")    contains    ${category}

Create Article With Categories
    [Arguments]    @{categories}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="article-form"]
    Fill Article Form
    Add Categories    .citation-form-panel.article-form    @{categories}
    Click    css=button[id="article-submit"]
    SLEEP    0.1s

Create Book With Categories
    [Arguments]    @{categories}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="book-form"]
    Fill Book Form
    Add Categories    .citation-form-panel.book-form    @{categories}
    Click    css=button[id="book-submit"]
    SLEEP    0.1s

Create Conference Article With Categories
    [Arguments]    @{categories}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="conference-article-form"]
    Fill Conference Article Form
    Add Categories    .citation-form-panel.conference-article-form    @{categories}
    Click    css=button[id="conf-submit"]
    SLEEP    0.1s

Create Article With Category
    [Arguments]    ${category}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="article-form"]
    Fill Article Form
    Add category    .citation-form-panel.article-form    ${category}
    Click    css=button[id="article-submit"]
    SLEEP    0.1s

Create Book With Category
    [Arguments]    ${category}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="book-form"]
    Fill Book Form
    Add category    .citation-form-panel.book-form    ${category}
    Click    css=button[id="book-submit"]
    SLEEP    0.1s

Create Conference Article With Category
    [Arguments]    ${category}

    Go To    ${HOME_URL}/citations/new
    Click    css=label[for="conference-article-form"]
    Fill Conference Article Form
    Add category    .citation-form-panel.conference-article-form    ${category}
    Click    css=button[id="conf-submit"]
    SLEEP    0.1s

