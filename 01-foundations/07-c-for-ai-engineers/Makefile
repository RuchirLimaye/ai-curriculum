CC := gcc
CFLAGS := -O2 -Wall -Wextra -fPIC
BUILD_DIR := build
LIB := $(BUILD_DIR)/libtiny_tensor.so

.PHONY: all test clean

all: $(LIB)

$(LIB): src/tiny_tensor.c
	mkdir -p $(BUILD_DIR)
	$(CC) $(CFLAGS) -shared $< -lm -o $@

test:
	python3 -m unittest discover -s tests -v

clean:
	rm -rf $(BUILD_DIR)
