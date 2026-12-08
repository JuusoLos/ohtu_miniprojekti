*** Settings ***
Resource        resource.robot
Suite Setup     Open And Configure Browser
Suite Teardown  Close Browser
Test Setup      Reset Database

*** Variables ***
${ARTICLE_FORM}     .citation-form-panel.article-form
${BOOK_FORM}        .citation-form-panel.book-form
${CONF_FORM}        .citation-form-panel.conference-article-form

*** Test Cases ***
Käyttäjä voi lisätä kategorian artikkelia luodessa
    Create Article With Category    luodessa
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testiartikkeli")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${ARTICLE_FORM}    luodessa

Käyttäjä voi lisätä kategorian artikkelia muokatessa
    Create Article
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testiartikkeli")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${ARTICLE_FORM}    muokatessa
    Citation Should Have Category    ${ARTICLE_FORM}    muokatessa

Yhdellä artikkelilla voi olla useampi kategoria luodessa
    Create Article With Categories    eka    toka    kolmas
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testiartikkeli")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${ARTICLE_FORM}    eka
    Citation Should Have Category    ${ARTICLE_FORM}    toka
    Citation Should Have Category    ${ARTICLE_FORM}    kolmas

Yhdellä artikkelilla voi olla useampi kategoria muokatessa
    Create Article
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testiartikkeli")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${ARTICLE_FORM}    ensimmäinen
    Add Category    ${ARTICLE_FORM}    toinen
    Citation Should Have Category    ${ARTICLE_FORM}    ensimmäinen
    Citation Should Have Category    ${ARTICLE_FORM}    toinen

Käyttäjä voi lisätä kategorian kirjaa luodessa
    Create Book With Category    luodessa
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testikirja")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${BOOK_FORM}    luodessa

Käyttäjä voi lisätä kategorian kirjaa muokatessa
    Create Book
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testikirja")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${BOOK_FORM}    muokatessa
    Citation Should Have Category    ${BOOK_FORM}    muokatessa

Yhdellä kirjalla voi olla useampi kategoria luodessa
    Create Book With Categories    eka    toka    kolmas
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testikirja")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${BOOK_FORM}    eka
    Citation Should Have Category    ${BOOK_FORM}    toka
    Citation Should Have Category    ${BOOK_FORM}    kolmas
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testikirja")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")

Yhdellä kirjalla voi olla useampi kategoria muokatessa
    Create Book
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testikirja")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${BOOK_FORM}    ensimmäinen
    Add Category    ${BOOK_FORM}    toinen
    Citation Should Have Category    ${BOOK_FORM}    ensimmäinen
    Citation Should Have Category    ${BOOK_FORM}    toinen

Käyttäjä voi lisätä kategorian konferenssi julkaisua luodessa
    Create Conference Article With Category    luodessa
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testijulkaisu")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${CONF_FORM}    luodessa

Käyttäjä voi lisätä kategorian konferenssi julkaisua muokatessa
    Create Conference Article
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testijulkaisu")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${CONF_FORM}    muokatessa
    Citation Should Have Category    ${CONF_FORM}    muokatessa

Yhdellä konferenssi julkaisulla voi olla useampi kategoria luodessa
    Create Conference Article With Categories    eka    toka    kolmas
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testijulkaisu")
    Click    css=label[for="show-edit-form"]:has-text("Muokkaa")
    Citation Should Have Category    ${CONF_FORM}    eka
    Citation Should Have Category    ${CONF_FORM}    toka
    Citation Should Have Category    ${CONF_FORM}    kolmas

Yhdellä konferenssi julkaisulla voi olla useampi kategoria muokatessa
    Create Conference Article
    Go To    ${HOME_URL}
    Click    css=a:has-text("Testijulkaisu")
    Click     css=label[for="show-edit-form"]:has-text("Muokkaa")
    Add Category    ${CONF_FORM}    ensimmäinen
    Add Category    ${CONF_FORM}    toinen
    Citation Should Have Category    ${CONF_FORM}    ensimmäinen
    Citation Should Have Category    ${CONF_FORM}    toinen
