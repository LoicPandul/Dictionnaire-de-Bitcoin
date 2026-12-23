The *Bitcoin Dictionary* defines the vocabulary of Bitcoin and its ecosystem. I wrote it so that readers who run into an unfamiliar term, in an article, in a BIP, or in the interface of a piece of software, can find an accurate explanation that requires no prior knowledge, and can then move from one definition to the next until everything makes sense.

This book is the English translation of the *Dictionnaire de Bitcoin*, which I wrote in French. The content and the structure are the same, except for a couple of entries that only make sense in French.

# WHY THIS DICTIONARY

Bitcoin has its own vocabulary, and it grows with every improvement proposal, every piece of software, and every protocol built on top of it. Technical documents use these words without explaining them, even though beginners do not know them yet. This book gathers these terms in one place and gives each of them a definition you can read without opening ten other pages first.

# WHAT THE BOOK CONTAINS

<!-- pour: essentiel -->
This edition gives the short definition of each term, in one or two sentences. The complete edition adds the full definitions, the diagrams, a part on people, a timeline, and the summaries of the BIPs, BOLTs, and bLIPs.

The book has two parts, followed by two indexes:
* The technical dictionary: the terms of Bitcoin and of the protocols that build on it, in alphabetical order.
* Companies, applications, and software: the companies, associations, software, wallets, hardware, and services that make up the ecosystem. The mechanisms they implement are defined in the technical dictionary.
<!-- fin -->
<!-- pour: complete -->
The book is made up of the following parts, in this order:
* The technical dictionary: the terms of Bitcoin and of the protocols that build on it, in alphabetical order, each with a full definition.
* Companies, applications, and software: the companies, associations, software, wallets, hardware, and services that make up the ecosystem. The mechanisms they implement are defined in the technical dictionary.
* People: the historical figures of Bitcoin and of the cypherpunk movement, along with the main personalities of the ecosystem.
* Timeline: the major events in the history of Bitcoin, of the cypherpunk movement, and of the cryptography that Bitcoin relies on, in the order in which they happened. Each date is cross-checked against at least 2 sources.
* BIPs, then BOLTs and bLIPs: the Bitcoin Improvement Proposals (BIPs) and the documents of the Lightning Network (BOLTs and bLIPs). Each entry gives a summary and a status, and the full definition follows the summary when there is one.
<!-- fin -->

# FINDING A TERM

<!-- pour: pdf -->
The entries of each part are in alphabetical order. The tab at the edge of the page shows the current letter, and the words at the top of the page are the first and last entries that begin on it.

The general index, at the end of the book, lists every title in one place, with its page. You can also look up an entry there by its French equivalent, or by the full form of an acronym. The index by category groups the entries by topic.
<!-- fin -->
<!-- pour: epub -->
The entries of each part are in alphabetical order. The table of contents of your e-reader leads to every entry, and the bar of letters at the start of each letter takes you to another one.

The general index, at the end of the book, lists every title in one place. You can also look up an entry there by its French equivalent, or by the full form of an acronym. The index by category groups the entries by topic.
<!-- fin -->

# READING GUIDE

Every entry of the technical dictionary follows the same format:
* Title: the term being defined.
* Category: the field it belongs to (Cryptography, Network, Wallet, etc.).
* Translation: the French equivalent of the term, when it differs from the English one.
<!-- pour: essentiel -->
* Definition: the explanation of the concept, in one or two sentences.
<!-- fin -->
<!-- pour: complete -->
* Definition: the explanation of the concept.
<!-- fin -->
<!-- pour: complete pdf -->
* See also: the terms related to this definition, each followed by its page.
<!-- fin -->
<!-- pour: complete epub -->
* See also: the terms related to this definition.
* Cited by: the entries that refer to this one.
<!-- fin -->

<!-- pour: complete -->
The first sentence of the definition says what the term is. The paragraphs that follow explain how it works, what it implies, and where it comes from, each one building on the one before. When needed, a note in italics at the end of the entry points out synonyms or common confusions.

The entries of the other parts read the same way. The entry for a person or a company begins with the role of the person or company it describes. The entry for a BIP, a BOLT, or a bLIP gives its identifier, its title, its status, and its summary. The status of a BIP is the one written in the BIP itself: Draft, Complete, Deployed, or Closed. A timeline event has a date, a short title, and a short text.

To get the most out of the book, follow the "See also" terms: they link the concepts together, and you move forward from definition to definition.
<!-- fin -->

# EDITORIAL PRINCIPLES

Publishing a dictionary means choosing the terms it contains. I include a term as soon as it has a link with Bitcoin or its ecosystem, because the ambition of this book is to cover the vocabulary of Bitcoin as exhaustively as possible, in the spirit of the professional dictionaries of other fields. In practice, the question is this one: "*Could a beginner studying Bitcoin come across this term in their research and want to understand what it means?*"

If the answer is yes, the term goes in, whether it is a technical concept, a piece of software, an algorithm, or a protocol related to Bitcoin, directly or not, including the protocols that build on it (Lightning, RGB, Liquid, Ark, etc.). More general terms from computer science or cryptography go in only if readers may come across them and Bitcoin cannot be understood without them. Nostr is covered only for its links with Bitcoin: the book defines the protocol itself and the uses that serve to pay or to trade bitcoins (zap, nutzap, *Nostr Wallet Connect*, Mostro), but not its specifications, the NIPs.

<!-- pour: complete -->
I set no length limit for the definitions. I prefer a long and accurate definition to a short and vague one.
<!-- fin -->

I check the facts at the source (BIPs, Bitcoin Core code, project documentation), and I date those that may change. The dictionary describes: it does not recommend any product.

<!-- pour: essentiel -->
An organization (company, brand, project, association) has its own entry when I consider it major, and the same rule applies to software and hardware. The ecosystem is hard to divide up, since concepts are carried by software, which is itself tied to organizations, and knowing these organizations helps in understanding the whole.
<!-- fin -->
<!-- pour: complete -->
For proper names, I follow these rules:
* A person has their own entry when they are among the historical figures of Bitcoin or of the cypherpunk movement (Satoshi Nakamoto, Hal Finney, or Wei Dai, for example), or among the main personalities of the ecosystem. The others are mentioned, when useful, in the definition of their contribution.
* An organization (company, brand, project, association) has its own entry when I consider it major, and the same rule applies to software and hardware. The ecosystem is hard to divide up, since concepts are carried by software, which is itself tied to organizations, and knowing these organizations helps in understanding the whole.
* The timeline is limited to major events. An event whose date could not be cross-checked against 2 sources is left out.
<!-- fin -->

# CONTRIBUTING

The *Bitcoin Dictionary* is an open project. You can suggest:
* a new term, with or without a definition
* a correction to a definition that seems wrong or imprecise to you
* a correction to a spelling mistake or a typo
* any other change

To do so, open a pull request or an issue on the project's GitHub repository (https://github.com/LoicPandul/Dictionnaire-de-Bitcoin/). The CONTRIBUTING file of the repository explains the procedure in English, and the editorial guidelines, written in French, set the writing conventions. Contributors are credited in the book under their GitHub username, unless they ask otherwise.

The text is published under the CC BY-NC-SA 4.0 license. The repository holds the most recent version of the work.

# DISCLAIMER

This dictionary is purely informative and educational. The information it contains is in no way financial, legal, or investment advice, and I accept no responsibility for how it may be used.

Bitcoin moves fast, and despite the care taken in writing this book, some information may become outdated. Check it against official sources and technical documentation, and consult the most recent version online.
