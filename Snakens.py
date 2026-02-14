import sys, subprocess, chess, pygame

class SnakensAI:
    def __init__(self):
        self.values = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330, 
                       chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000}
        
    def evaluate(self, board):
        if board.is_checkmate(): return -99999 if board.turn else 99999
        score = 0
        
        for sq, p in board.piece_map().items():
            val = self.values[p.piece_type]
            score += val if p.color == chess.WHITE else -val

        for sq in [chess.B8, chess.C8, chess.F8, chess.G8]:
            p = board.piece_at(sq)
            if p and p.color == chess.BLACK:
                score += 30

        center_squares = [chess.D4, chess.E4, chess.D5, chess.E5]
        for sq in center_squares:
            p = board.piece_at(sq)
            if p:
                if p.color == chess.BLACK: score -= 25
                else: score += 25

        for sq, p in board.piece_map().items():
            if p.color == chess.BLACK:
                row = chess.square_rank(sq)
                if row < 4:
                    score -= 10 * (4 - row)

        return score

    def search(self, board, depth, alpha, beta, maximizing):
        if depth == 0 or board.is_game_over(): return self.evaluate(board)
        
        def move_score(move):
            if board.is_capture(move): return 100
            if move.to_square in [chess.D4, chess.E4, chess.D5, chess.E5]: return 50
            return 0

        moves = sorted(board.legal_moves, key=move_score, reverse=True)
        
        v = -float('inf') if maximizing else float('inf')
        for m in moves:
            board.push(m)
            res = self.search(board, depth-1, alpha, beta, not maximizing)
            board.pop()
            if maximizing: v = max(v, res); alpha = max(alpha, v)
            else: v = min(v, res); beta = min(beta, v)
            if beta <= alpha: break
        return v

class SnakensGUI:
    def __init__(self):
        pygame.init()
        self.size = 400
        self.sq = self.size // 8
        self.screen = pygame.display.set_mode((self.size + 20, self.size))
        pygame.display.set_caption("🐍 Snakens")
        self.board = chess.Board()
        self.ai = SnakensAI()
        self.selected = None
        self.font = pygame.font.SysFont("segoeuisymbol", 45) 

    def draw(self):
        colors = [pygame.Color("#EBECD0"), pygame.Color("#779556")]
        glyphs = {'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
                  'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'}
        for r in range(8):
            for c in range(8):
                idx = chess.square(c, 7-r)
                pygame.draw.rect(self.screen, colors[(r+c)%2], (c*self.sq, r*self.sq, self.sq, self.sq))
                if self.selected == idx:
                    pygame.draw.rect(self.screen, (255, 0, 0), (c*self.sq, r*self.sq, self.sq, self.sq), 3)
                p = self.board.piece_at(idx)
                if p:
                    txt = self.font.render(glyphs[p.symbol()], True, (0,0,0))
                    self.screen.blit(txt, (c*self.sq + 2, r*self.sq - 8))
        pygame.draw.rect(self.screen, (20,20,20), (self.size, 0, 20, self.size))

    def run(self):
        while not self.board.is_game_over():
            self.draw(); pygame.display.flip()
            if self.board.turn == chess.BLACK:
                best_m = None; best_v = float('inf')
                for m in self.board.legal_moves:
                    self.board.push(m)
                    v = self.ai.search(self.board, 3, -float('inf'), float('inf'), True)
                    self.board.pop()
                    if v < best_v: best_v = v; best_m = m
                if best_m: self.board.push(best_m)
                continue
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    c, r = ev.pos[0]//self.sq, 7-(ev.pos[1]//self.sq)
                    if c >= 8: continue
                    sq = chess.square(c, r)
                    if self.selected is None:
                        if self.board.piece_at(sq) and self.board.piece_at(sq).color == chess.WHITE: self.selected = sq
                    else:
                        m = chess.Move(self.selected, sq)
                        if m in self.board.legal_moves: self.board.push(m)
                        self.selected = None

if __name__ == "__main__":
    SnakensGUI().run()
