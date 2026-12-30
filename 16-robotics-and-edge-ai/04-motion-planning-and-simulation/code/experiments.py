from .implementation import check_path_collision_free
if __name__ == "__main__":
    print({"safe": check_path_collision_free([(0,0), (1,1), (10,10)], [(5,5,1.0)], 0.5)})
