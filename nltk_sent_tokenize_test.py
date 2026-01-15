import nltk
nltk.download('punkt')

sample_text = "NISTIR 8259 contrasts IoT with conventional IT devices, noting that traditional IT systems already include mature cybersecurity features, while IoT devices often lack them. It urges manufacturers to build similar security capabilities into IoT products to make them as securable and trustworthy as conventional IT devices."

print(nltk.sent_tokenize(sample_text))
