CC = gcc
CFLAGS = -Wall -Wextra -O3 -fPIC
TARGET_LIB = libtree_engine.so
TARGET_WIN = tree_engine.dll
TEST_BIN = test_engine

all: $(TARGET_LIB)

$(TARGET_LIB): tree_engine.c tree_engine.h
	$(CC) $(CFLAGS) -shared -o $@ tree_engine.c

win: tree_engine.c tree_engine.h
	$(CC) $(CFLAGS) -shared -o $(TARGET_WIN) tree_engine.c

test: tree_engine.c tree_engine.h test_engine.c
	$(CC) -Wall -Wextra -O2 tree_engine.c test_engine.c -o $(TEST_BIN)
	./$(TEST_BIN)

clean:
	rm -f *.o *.so *.dll $(TEST_BIN) $(TEST_BIN).exe
