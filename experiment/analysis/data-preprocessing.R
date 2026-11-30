# Data preprocessing, Exps1+2

# Input:  ../data/raw/results-anonymized.csv (see anonymize-raw-data.R)
# Output: ../data/processed/*.csv, used by e1a-analysis.Rnw and e1a-trial-order.Rnw

# run from the folder of this script
if (requireNamespace("rstudioapi", quietly = TRUE) && rstudioapi::isAvailable()) {
  setwd(dirname(rstudioapi::getSourceEditorContext()$path))
}


# load required packages
library(tidyverse)
data <- read.csv("../data/raw/results-anonymized.csv", encoding = "UTF-8", col.names=letters[1:16], sep=",", 
                 header=FALSE, fill=TRUE,  colClasses="character", 
                 blank.lines.skip=TRUE, comment.char="#", strip.white=TRUE)

data <- data.frame(
  Subj=data$a, 
  ID=data$b, 
  Type=data$c, 
  Condition=data$f, 
  ItemNo=data$g, 
  RegionNo=data$h, 
  Word=data$i, 
  Response=data$j)

# replace participant by factor of running numbers (will be random effect)
data$Subj <- as.factor(as.character(data$Subj))
levels(data$Subj) <- 1:length(unique(data$Subj))
length(unique(data$Subj))

d <- data %>% separate(Condition, c("TrialType",  "Fac1", "Fac2", "ItemNr"), sep = "_")

# reading data
readingData = d %>%
  filter(Type == "SubHtmlFlash") %>%
  select(c(Subj, TrialType, Fac1, Fac2, ReadTimes = Response, ItemNo, RegionNo, Word)) %>%
  mutate(ReadTimes = as.numeric(ReadTimes))

# comprehension question data
compQData = d %>%
  filter(Type == "QuestionAlt") %>%
  select(c(Subj, TrialType, Fac1, Fac2, Correct = Response, ItemNo, RegionNo, Word)) %>%
  mutate(Correct = as.numeric(Correct))

# unpack demographics info
dg <- data %>%
  filter(Type == "Form", RegionNo == "age") %>%
  select(c(Subj, Age = Word)) %>%
  mutate(Age = as.numeric(Age))

dg_lang <- data %>% filter(RegionNo == "language") %>%
  select(c(Subj, Language = Word))

dg = left_join(dg, dg_lang, by = "Subj")

table(dg$Language) 
dg$GermanSpeaker = case_when(grepl("deutsch", dg$Language) ~ TRUE,
                             grepl("Deutsch", dg$Language) ~ TRUE,
                             grepl("Ja", dg$Language) ~ TRUE,
                             TRUE ~ FALSE)
table(dg$GermanSpeaker)
# all are german speakers

table(dg$Age)  # 19-62
str(boxplot(dg$Age))
mean(dg$Age)          # 36.71667

# writing files
data.e1b <- readingData %>% filter(TrialType == "target1a") %>%
  select(Subj, ItemNo, antType = Fac1, pronCont = Fac2, RegionNo, Word, ReadTimes)
write_csv(data.e1b, file="../data/processed/e1a_reading.csv")

compQ.e1a <- compQData %>% filter(TrialType == "target1a") %>%
  select(Subj, ItemNo, antType = Fac1, pronCont = Fac2, Correct, Question = RegionNo, Answer = Word)
write_csv(compQ.e1a, file="../data/processed/e1a_compQ.csv")

data.e1b <- readingData %>% filter(TrialType == "target1b") %>%
  select(Subj, ItemNo, antType = Fac1, pronCont = Fac2, RegionNo, Word, ReadTimes)
write_csv(data.e1b, file="../data/processed/e1b_reading.csv")

compQ.e1b <- compQData %>% filter(TrialType == "target1b") %>%
  select(Subj, ItemNo, antType = Fac1, pronCont = Fac2, Correct, Question = RegionNo, Answer = Word)
write_csv(compQ.e1b, file="../data/processed/e1b_compQ.csv")

d <- d %>% filter(Type != "Form", TrialType != "example",  TrialType != "practice")
write_csv(d, file="../data/processed/data_all.csv")

