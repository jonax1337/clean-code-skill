use std::fmt;

use crate::error::Error;

/// The name of a part or a job in its one stored spelling: lowercase words joined by dashes.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct Name(String);

impl Name {
    pub fn parse(text: &str) -> Result<Name, Error> {
        let words: Vec<String> = text
            .split(|c: char| c.is_whitespace() || c == '_' || c == '-')
            .filter(|word| !word.is_empty())
            .map(str::to_lowercase)
            .collect();
        if words.is_empty() || !words.iter().all(|word| word.chars().all(char::is_alphanumeric)) {
            return Err(Error::InvalidName(text.to_string()));
        }
        Ok(Name(words.join("-")))
    }
}

impl fmt::Display for Name {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.pad(&self.0)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn spellings_of_a_name_are_the_same() {
        let name = Name::parse("brake-pad").unwrap();
        for spelling in ["Brake-Pad", "brake_pad", " BRAKE  pad "] {
            assert_eq!(Name::parse(spelling).unwrap(), name);
        }
    }

    #[test]
    fn rejects_names_without_words_or_with_symbols() {
        for text in ["", " - ", "pad/left", "pad\u{7}"] {
            assert_eq!(Name::parse(text), Err(Error::InvalidName(text.to_string())));
        }
    }
}
