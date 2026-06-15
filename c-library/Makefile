# Makefile - 3-Fazlı Sistem Güç Ölçümü Kütüphanesi
# 3-Phase Power Measurement Library

CC := gcc
CFLAGS := -Wall -Wextra -O2 -fPIC -std=c99
LDFLAGS := -lm

# Directories
SRC_DIR := .
OBJ_DIR := build
BIN_DIR := bin
LIB_DIR := lib

# Source files
LIBRARY_SRC := power_measurement.c
LIBRARY_OBJ := $(OBJ_DIR)/power_measurement.o

EXAMPLE_BASIC_SRC := example_basic.c
EXAMPLE_BASIC_OBJ := $(OBJ_DIR)/example_basic.o

EXAMPLE_DEVICE_SRC := example_device.c
EXAMPLE_DEVICE_OBJ := $(OBJ_DIR)/example_device.o

# Targets
LIBRARY := $(LIB_DIR)/libpower.a
SHARED_LIBRARY := $(LIB_DIR)/libpower.so
EXAMPLE_BASIC := $(BIN_DIR)/example_basic
EXAMPLE_DEVICE := $(BIN_DIR)/example_device

# Default target
.PHONY: all
all: $(LIBRARY) $(SHARED_LIBRARY) $(EXAMPLE_BASIC) $(EXAMPLE_DEVICE)

# Create directories
$(OBJ_DIR):
	@mkdir -p $(OBJ_DIR)

$(BIN_DIR):
	@mkdir -p $(BIN_DIR)

$(LIB_DIR):
	@mkdir -p $(LIB_DIR)

# Compile library object
$(LIBRARY_OBJ): $(LIBRARY_SRC) | $(OBJ_DIR)
	@echo "🔧 Compiling $(LIBRARY_SRC)..."
	@$(CC) $(CFLAGS) -c $< -o $@

# Compile example objects
$(EXAMPLE_BASIC_OBJ): $(EXAMPLE_BASIC_SRC) | $(OBJ_DIR)
	@echo "🔧 Compiling $(EXAMPLE_BASIC_SRC)..."
	@$(CC) $(CFLAGS) -c $< -o $@

$(EXAMPLE_DEVICE_OBJ): $(EXAMPLE_DEVICE_SRC) | $(OBJ_DIR)
	@echo "🔧 Compiling $(EXAMPLE_DEVICE_SRC)..."
	@$(CC) $(CFLAGS) -c $< -o $@

# Create static library
$(LIBRARY): $(LIBRARY_OBJ) | $(LIB_DIR)
	@echo "📦 Creating static library $(LIBRARY)..."
	@ar rcs $@ $^
	@echo "✓ Static library created!"

# Create shared library
$(SHARED_LIBRARY): $(LIBRARY_OBJ) | $(LIB_DIR)
	@echo "📚 Creating shared library $(SHARED_LIBRARY)..."
	@$(CC) -shared -o $@ $^ $(LDFLAGS)
	@echo "✓ Shared library created!"

# Build examples
$(EXAMPLE_BASIC): $(EXAMPLE_BASIC_OBJ) $(LIBRARY_OBJ) | $(BIN_DIR)
	@echo "🔗 Linking $(EXAMPLE_BASIC)..."
	@$(CC) $^ -o $@ $(LDFLAGS)
	@echo "✓ $(EXAMPLE_BASIC) built!"

$(EXAMPLE_DEVICE): $(EXAMPLE_DEVICE_OBJ) $(LIBRARY_OBJ) | $(BIN_DIR)
	@echo "🔗 Linking $(EXAMPLE_DEVICE)..."
	@$(CC) $^ -o $@ $(LDFLAGS)
	@echo "✓ $(EXAMPLE_DEVICE) built!"

# Run examples
.PHONY: run-basic
run-basic: $(EXAMPLE_BASIC)
	@echo "▶️  Running basic example..."
	@./$(EXAMPLE_BASIC)

.PHONY: run-device
run-device: $(EXAMPLE_DEVICE)
	@echo "▶️  Running device example..."
	@./$(EXAMPLE_DEVICE)

.PHONY: run
run: run-basic run-device

# Clean
.PHONY: clean
clean:
	@echo "🧹 Cleaning build artifacts..."
	@rm -rf $(OBJ_DIR) $(LIB_DIR) $(BIN_DIR)
	@rm -f *.log power_*.csv power_*.txt
	@echo "✓ Cleaned!"

# Clean all including generated files
.PHONY: distclean
distclean: clean
	@echo "🗑️  Full cleanup..."
	@rm -f *.o *.a *.so

# Help
.PHONY: help
help:
	@echo "╔════════════════════════════════════════════════════╗"
	@echo "║  3-Phase Power Measurement Library - Makefile      ║"
	@echo "╚════════════════════════════════════════════════════╝"
	@echo ""
	@echo "📚 Available targets:"
	@echo ""
	@echo "  make all              - Build everything"
	@echo "  make run-basic        - Build and run basic example"
	@echo "  make run-device       - Build and run device example"
	@echo "  make run              - Build and run all examples"
	@echo "  make clean            - Clean build artifacts"
	@echo "  make distclean        - Full cleanup"
	@echo "  make help             - Show this help message"
	@echo ""

# Info
.PHONY: info
info:
	@echo "╔════════════════════════════════════════════════════╗"
	@echo "║           Build Configuration                      ║"
	@echo "╚════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Compiler: $(CC)"
	@echo "CFLAGS: $(CFLAGS)"
	@echo "LDFLAGS: $(LDFLAGS)"
	@echo ""
	@echo "Output directories:"
	@echo "  - Object files: $(OBJ_DIR)/"
	@echo "  - Libraries: $(LIB_DIR)/"
	@echo "  - Binaries: $(BIN_DIR)/"
	@echo ""
